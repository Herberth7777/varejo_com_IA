"""Construa um painel local de controladoria a partir de uma posição da rede."""
import argparse
import csv
import hashlib
import json
import os
import sqlite3
import sys
import tempfile
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

PASTA = Path(__file__).resolve().parent
sys.path.insert(0, str(PASTA.parent))
from identidade_visual import aplicar, validar_rede


def texto(row, campo):
    valor = row.get(campo)
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"Preencha {campo} como texto.")
    return valor.strip()


def dinheiro(row, campo, opcional=False):
    v = row.get(campo)
    if opcional and v in (None, ""):
        return None
    s = str(v).strip()
    if "," in s:
        if "." in s:
            raise ValueError(f"{campo}: use valores sem separadores de milhar.")
        s = s.replace(",", ".")
    try:
        n = Decimal(s)
        if not n.is_finite() or n != n.quantize(Decimal(".01")) or abs(n) >= 10**12:
            raise ValueError
        return int(n * 100)
    except (ValueError, InvalidOperation):
        raise ValueError(f"{campo}: valor monetário inválido ({v}).") from None


def data(row, campo):
    return date.fromisoformat(texto(row, campo))


def registros(d, k, chave):
    if k not in d:
        return None
    rows = d[k]
    if not isinstance(rows,list):
        raise ValueError(f"{k} precisa ser uma lista.")
    vistos = set()
    for i,r in enumerate(rows,1):
        if not isinstance(r,dict):
            raise ValueError(f"{k}: linha {i} inválida.")
        key = texto(r,chave)
        if key in vistos:
            raise ValueError(f"{k}: chave repetida {key}.")
        vistos.add(key)
        texto(r,"origem")
    return rows


TABELAS = ("contas", "titulos", "lojas", "giro", "acoes", "direcionadores")


def carregar(arquivo):
    if arquivo.suffix.lower()==".xlsx" and arquivo.is_file():
        try:
            from openpyxl import load_workbook
        except ImportError:
            raise ValueError("Para ler Excel instale openpyxl ou use CSV.") from None
        livro=load_workbook(arquivo,read_only=True,data_only=True)
        try:
            if "corte" not in livro.sheetnames:
                raise ValueError("O Excel deve conter a aba corte com cabeçalhos e uma linha.")
            d={}
            for nome in ("corte", *TABELAS):
                if nome not in livro.sheetnames:
                    continue
                linhas=iter(livro[nome].values)
                cols=list(next(linhas,()))
                while cols and cols[-1] is None:
                    cols.pop()
                if not cols or len(cols)!=len(set(cols)) or not all(isinstance(c,str) and c.strip() for c in cols):
                    raise ValueError(f"{nome}: confira os cabeçalhos no Excel.")
                rows=[]
                for idx,linha in enumerate(linhas,2):
                    if not any(v is not None for v in linha):
                        continue
                    if any(v is not None for v in linha[len(cols):]):
                        raise ValueError(f"{nome}, linha {idx}: valor sem cabeçalho.")
                    r={}
                    for k,v in zip(cols,linha):
                        if isinstance(v,date):
                            v=v.strftime("%Y-%m-%d")
                        r[k]=v
                    rows.append(r)
                if nome=="corte":
                    if len(rows)!=1:
                        raise ValueError("A aba corte precisa de uma linha de dados.")
                    d.update(rows[0])
                else:
                    d[nome]=rows
            return d
        finally:
            livro.close()
    if arquivo.is_file():
        return json.loads(arquivo.read_text(encoding="utf-8-sig"))
    d=json.loads((arquivo/"corte.json").read_text(encoding="utf-8-sig"))
    for nome in TABELAS:
        tab=arquivo/(nome+".csv")
        if tab.is_file():
            with tab.open(encoding="utf-8-sig",newline="") as f:
                reader=csv.DictReader(f,delimiter=";")
                if not reader.fieldnames or len(set(reader.fieldnames))!=len(reader.fieldnames):
                    raise ValueError(f"{nome}: cabeçalho ausente ou duplicado.")
                rows=list(reader)
                if any(None in r for r in rows):
                    raise ValueError(f"{nome}: linha com mais valores que colunas.")
                d[nome]=rows
    return d


def ler_contas(d,corte):
    rows=registros(d,"contas","conta")
    if not rows:
        return None
    contas=[]
    for r in rows:
        if data(r,"data")!=corte:
            raise ValueError("Aberturas de caixa de datas diferentes. Confira "+r["conta"])
        saldo=dinheiro(r,"saldo")
        razao=dinheiro(r,"razao",True)
        contas.append({"conta":texto(r,"conta"),"saldo":saldo,"razao":razao,
                       "diferenca":None if razao is None else saldo-razao,"origem":texto(r,"origem")})
    return contas


def ler_titulos(d,corte):
    rows=registros(d,"titulos","id")
    if rows is None:
        return None
    titulos=[]
    for r in rows:
        tipo,grupo,certeza=(texto(r,k) for k in ("tipo","grupo","certeza"))
        if tipo not in ("entrada","saida") or certeza not in ("documentado","estimado"):
            raise ValueError(f"{r['id']}: confira tipo e certeza.")
        if grupo=="fornecedor" and tipo!="saida":
            raise ValueError("O grupo fornecedor representa obrigações a pagar.")
        venc=data(r,"vencimento") if r.get("vencimento") else None
        if certeza=="documentado" and venc is None:
            raise ValueError("Obrigação ou direito documentado requer vencimento: "+r["id"])
        original=dinheiro(r,"valor")
        pago=dinheiro(r,"baixado")
        if not 0<=pago<=original:
            raise ValueError("Baixa fora dos limites: "+r["id"])
        if not original-pago:
            continue
        previsto=data(r,"previsao") if r.get("previsao") else None
        if previsto and previsto<corte:
            raise ValueError(f"{r['id']}: informe uma nova previsão ou deixe-a em branco.")
        if not previsto and venc and venc>=corte:
            previsto=venc
        idade=(corte-venc).days if venc and certeza=="documentado" else 0
        titulos.append({"id":texto(r,"id"),"parte":texto(r,"parte"),"tipo":tipo,"grupo":grupo,
                        "certeza":certeza,"valor":original,"baixado":pago,"aberto":original-pago,
                        "vencimento":venc.isoformat() if venc else None,"previsao":previsto.isoformat() if previsto else None,
                        "idade":max(0,idade),"origem":texto(r,"origem")})
    return titulos


def projetar(corte,saldo,titulos,dias,so_documentado):
    por_dia=defaultdict(lambda:{"entrada":0,"saida":0,"ids":[]})
    for t in titulos:
        if not t["previsao"] or (so_documentado and t["certeza"]=="estimado"):
            continue
        dia=date.fromisoformat(t["previsao"])
        if t["tipo"]=="entrada":
            dia+=timedelta(days=dias)
        grupo=por_dia[dia]
        grupo[t["tipo"]]+=t["aberto"]
        grupo["ids"].append(t["id"])
    serie=[]
    for i in range(28):
        dia=corte+timedelta(days=i)
        mov=por_dia[dia]
        abertura=saldo
        saldo+=mov["entrada"]-mov["saida"]
        serie.append({"data":dia.isoformat(),"abertura":abertura,**mov,"saldo":saldo})
    return serie


def quantidade(r,k):
    if r.get(k) in (None,""):
        return None
    s=str(r[k])
    if not s.isascii() or not s.isdigit():
        raise ValueError(k+" precisa ser uma contagem inteira não negativa.")
    return int(s)


def ler_lojas(d,corte):
    rows=registros(d,"lojas","loja")
    if not rows:
        return []
    inicio,fim=(data(d,k) for k in ("resultado_inicio","resultado_fim"))
    if not inicio<=fim<=corte:
        raise ValueError("Resultado precisa de um período encerrado até o corte.")
    lojas=[]
    for r in rows:
        comp=r.get("comparavel")
        if comp not in (True,False,"sim","nao"):
            raise ValueError("Indique comparavel como sim ou nao por loja.")
        loja={"loja":texto(r,"loja"),"origem":texto(r,"origem"),"comparavel":comp in (True,"sim")}
        for k in ("receita","cmv","despesas","orc_resultado","receita_base","orc_receita","orc_cmv","orc_despesas"):
            loja[k]=dinheiro(r,k,k!="receita")
        if all(loja[k] is not None for k in ("orc_receita","orc_cmv","orc_despesas")):
            orcado=loja["orc_receita"]-loja["orc_cmv"]-loja["orc_despesas"]
            if loja["orc_resultado"] not in (None,orcado):
                raise ValueError(f"{loja['loja']}: resultado orçado não concilia com seus componentes.")
            loja["orc_resultado"]=orcado
        if loja["comparavel"] and loja["receita_base"] is None:
            raise ValueError(f"{loja['loja']}: receita_base ausente na comparação.")
        for k in ("cupons","unidades"):
            loja[k]=quantidade(r,k)
        lojas.append(loja)
    if any(l["comparavel"] for l in lojas):
        ini_base,fim_base=(data(d,k) for k in ("base_inicio","base_fim"))
        if not ini_base<=fim_base<inicio:
            raise ValueError("Confira as datas do período de comparação.")
    return lojas


def ler_giro(d, corte):
    linhas = registros(d, "giro", "id") or []
    if not linhas:
        return []
    inicio, fim = data(d, "giro_inicio"), data(d, "giro_fim")
    if not inicio <= fim <= corte:
        raise ValueError("Confira o período de fluxos e saldos médios do giro.")
    dias = (fim - inicio).days + 1
    vistos = set()
    resultado = []
    for r in linhas:
        loja, departamento = texto(r, "loja"), texto(r, "departamento")
        if (loja, departamento) in vistos:
            raise ValueError("Loja e departamento repetidos na posição de giro.")
        vistos.add((loja, departamento))
        linha = {"loja": loja, "departamento": departamento, "origem": texto(r, "origem")}
        for campo in ("estoque_custo", "fornecedores_mercadoria", "estoque_medio", "cmv_periodo",
                      "receber_medio", "vendas_prazo", "fornecedores_medio", "compras_prazo"):
            valor = dinheiro(r, campo, opcional=True)
            if valor is not None and valor < 0:
                raise ValueError(f"{campo}: concilie créditos e ajustes antes de calcular o giro.")
            linha[campo] = valor
        est, forn = linha["estoque_custo"], linha["fornecedores_mercadoria"]
        linha["exposicao"] = est - forn if None not in (est, forn) else None
        for chave, saldo, fluxo in (("pme","estoque_medio","cmv_periodo"),
                                    ("pmr","receber_medio","vendas_prazo"),
                                    ("pmp","fornecedores_medio","compras_prazo")):
            linha[chave] = dias * linha[saldo] / linha[fluxo] if linha[saldo] is not None and linha[fluxo] else None
        prazos = [linha[k] for k in ("pme","pmr","pmp")]
        linha["ciclo"] = prazos[0]+prazos[1]-prazos[2] if None not in prazos else None
        resultado.append(linha)
    return resultado


def ler_acoes(d, corte):
    resultado = []
    for r in registros(d, "acoes", "id") or []:
        acao = {k:texto(r,k) for k in ("id","decisao","responsavel","indicador","estado","origem")}
        if acao["estado"] not in ("aberta", "em andamento", "concluida"):
            raise ValueError("Estado de ação desconhecido.")
        prazo = data(r,"prazo")
        acao.update(prazo=prazo.isoformat(), vencida=prazo<corte and acao["estado"]!="concluida")
        resultado.append(acao)
    return resultado


def ler_direcionadores(d, corte):
    linhas = []
    for r in registros(d, "direcionadores", "id") or []:
        inicio, fim = data(r, "inicio"), data(r, "fim")
        if not inicio <= fim <= corte:
            raise ValueError("Confira o período da despesa realizada.")
        valores = []
        for sufixo in ("orc", "real"):
            q = quantidade(r, "qtd_" + sufixo)
            tarifa = dinheiro(r, "preco_" + sufixo)
            if q is None or tarifa < 0:
                raise ValueError("Informe quantidade inteira e tarifa não negativa.")
            valores.append((q, tarifa))
        (q0, p0), (q1, p1) = valores
        linhas.append({"despesa": texto(r,"despesa"), "centro":texto(r,"centro"), "unidade":texto(r,"unidade"),
                       "inicio":inicio.isoformat(), "fim":fim.isoformat(), "origem":texto(r,"origem"),
                       "orcado":q0*p0, "realizado":q1*p1, "efeito_volume":(q1-q0)*p0,
                       "efeito_preco":q1*(p1-p0), "q0":q0, "p0":p0, "q1":q1, "p1":p1})
    return linhas


def calcular(d):
    corte=data(d,"corte")
    contas=ler_contas(d,corte)
    titulos=ler_titulos(d,corte)
    lojas=ler_lojas(d,corte)
    giro = ler_giro(d, corte)
    acoes = ler_acoes(d, corte)
    drivers = ler_direcionadores(d, corte)
    if not contas and titulos is None and not any((lojas, giro, acoes, drivers)):
        raise ValueError("Forneça ao menos um bloco de dados de controladoria.")
    caixa=sum(c["saldo"] for c in contas) if contas else None
    cenarios={}
    if caixa is not None and titulos is not None:
        for atraso in (0,3,7):
            for doc in (0,1):
                cenarios[f"{atraso}-{doc}"]=projetar(corte,caixa,titulos,atraso,doc)
    piso=dinheiro(d,"piso",True)
    if piso is not None and piso<0:
        raise ValueError("Piso de caixa negativo.")
    return {"corte":corte.isoformat(),"escopo":texto(d,"escopo"),"caixa":caixa,"piso":piso,
            "direcionadores":drivers,"giro":giro,"periodo_giro":[d.get("giro_inicio"),d.get("giro_fim")],"acoes":acoes,
            "contas":contas,"titulos":titulos,"lojas":lojas,"cenarios":cenarios,
            "cobertura":texto(d,"cobertura"),"periodo":[d.get("resultado_inicio"),d.get("resultado_fim")],
            "base":[d.get("base_inicio"),d.get("base_fim")]}


def publicar(pasta,d,destino,rede):
    pasta.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(pasta/"historico.sqlite",timeout=45) as db:
        db.execute("CREATE TABLE IF NOT EXISTS posicoes(id INTEGER PRIMARY KEY,hash TEXT UNIQUE,corte TEXT,fonte TEXT)")
        fonte=json.dumps(d,sort_keys=True,ensure_ascii=False,allow_nan=False)
        hash_=hashlib.sha256(fonte.encode()).hexdigest()
        db.execute("INSERT OR IGNORE INTO posicoes(hash,corte,fonte) VALUES(?,?,?)",(hash_,d["corte"],fonte))
        db.commit()
        db.execute("BEGIN IMMEDIATE")
        versoes=[]
        for id_, fonte in db.execute("SELECT id,fonte FROM posicoes ORDER BY corte DESC,id DESC"):
            versoes.append({"id":id_,**calcular(json.loads(fonte))})
        modelo=(PASTA/"painel.template.html").read_text(encoding="utf-8")
        pacote=json.dumps({"rede":rede,"versoes":versoes},ensure_ascii=False).replace("<","\\u003c")
        html=aplicar(modelo,rede).replace("__POSICAO__",pacote)
        with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=pasta,delete=False) as f:
            temp=Path(f.name)
            try:
                f.write(html)
            except BaseException:
                temp.unlink(missing_ok=True)
                raise
        try:
            os.replace(temp,destino)
        finally:
            temp.unlink(missing_ok=True)
    return destino


def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--demo",action="store_true")
    g.add_argument("--entrada",type=Path,help="JSON, XLSX ou pasta com corte.json e tabelas CSV UTF-8")
    p.add_argument("--rede")
    a=p.parse_args()
    try:
        if a.demo and a.rede or not a.demo and a.rede=="demonstracao":
            raise ValueError("A demonstração tem área própria.")
        rede="demonstracao" if a.demo else validar_rede(a.rede)
        d=carregar(PASTA/"exemplo.json" if a.demo else a.entrada)
        calcular(d)
        pasta=PASTA/"local"/rede
        print(publicar(pasta,d,pasta/"painel.html",rede))
    except (ValueError,OSError,KeyError,TypeError,sqlite3.Error,csv.Error) as e:
        p.exit(1,f"Controladoria: {e}\n")


if __name__=="__main__":
    main()
