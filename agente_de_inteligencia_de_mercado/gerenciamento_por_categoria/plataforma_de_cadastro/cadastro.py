"""Central local de fichas de fornecedor. Python 3.9+."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import sqlite3
import sys
import unicodedata
from urllib.parse import urlsplit

PASTA=Path(__file__).resolve().parent
sys.path.insert(0,str(PASTA.parents[2]))
from identidade_visual import aplicar, validar_rede

ETAPAS=("Cadastro","Fiscal","GC","ERP")
class Conflito(ValueError):
    pass


def leitura(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def normal(v):
    return " ".join(re.findall(r"[a-z0-9]+",unicodedata.normalize("NFKD",v).encode("ascii","ignore").decode().lower()))


def string(obj,k):
    v=obj.get(k)
    if not isinstance(v,str) or not v.strip():
        raise ValueError(f"Preencha {k} como texto.")
    return v.strip()


def verificar_padrao(p):
    string(p,"nome")
    if p.get("separador") not in (";",",","\t"):
        raise ValueError("Escolha ponto e vírgula, vírgula ou tabulação.")
    if not isinstance(p.get("campos"),list) or not p["campos"]:
        raise ValueError("Defina a lista ordenada de campos.")
    nomes=set()
    for c in p["campos"]:
        nome=string(c,"saida")
        if nome!=c["saida"] or nome in nomes or c.get("etapa") not in ETAPAS[:-1]:
            raise ValueError("Coluna duplicada, com espaços externos ou área inválida: "+nome)
        nomes.add(nome)
        if not isinstance(c.get("obrigatorio"),bool):
            raise ValueError("Indique obrigatorio como true ou false em "+nome)
        if c.get("formato","texto") not in ("texto","maiusculas","minusculas"):
            raise ValueError("Formato desconhecido em "+nome)
        if "digitos" in c and (type(c["digitos"]) is not int or not 1<=c["digitos"]<=100):
            raise ValueError("digitos deve estar entre 1 e 100.")
        if not isinstance(c.get("fontes",[]),list) or not all(isinstance(k,str) and k.strip() for k in c.get("fontes",[])):
            raise ValueError("fontes deve ser uma lista de cabeçalhos.")
        codigos=set()
        if "opcoes" in c and (not isinstance(c["opcoes"],list) or not c["opcoes"]):
            raise ValueError("Preencha o catálogo antes de ativar o vínculo.")
        for op in c.get("opcoes",[]):
            codigo=string(op,"codigo")
            string(op,"descricao")
            if codigo in codigos or codigo!=op["codigo"]:
                raise ValueError("Código interno duplicado ou com espaços: "+codigo)
            if not isinstance(op.get("aliases",[]),list) or not all(isinstance(v,str) for v in op.get("aliases",[])):
                raise ValueError("aliases deve conter textos.")
            codigos.add(codigo)
    return p


def padrao(db):
    r=db.execute("SELECT dados FROM padrao WHERE id=1").fetchone()
    if r:
        return json.loads(r[0])
    modelo=leitura(PASTA/"padrao-exemplo.json")
    modelo["nome"]="Modelo inicial · personalizar para a empresa"
    for campo in modelo["campos"]:
        campo.pop("opcoes",None)
        if campo["saida"]=="GRUPO_ERP":
            campo["fontes"]=[]  # O código interno precisa vir da empresa.
    return modelo


def inicializar(path):
    path.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(path) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS padrao(id INTEGER PRIMARY KEY,dados TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS fichas(id INTEGER PRIMARY KEY, fornecedor TEXT, referencia TEXT,
            hash TEXT, etapa TEXT, versao INTEGER, dados TEXT, UNIQUE(fornecedor,referencia));
        CREATE TABLE IF NOT EXISTS vinculos(fornecedor TEXT, campo TEXT, termo TEXT, codigo TEXT,
            PRIMARY KEY(fornecedor,campo,termo));
        """)


def evento(etapa,acao):
    return {"etapa":etapa,"acao":acao,"quando":datetime.now(timezone.utc).isoformat(timespec="seconds")}


def ficha_csv(entrada):
    texto=string(entrada,"csv").lstrip("\ufeff")
    separador=csv.Sniffer().sniff(texto.splitlines()[0],delimiters=";,\t")
    reader=csv.reader(io.StringIO(texto,newline=""),separador,strict=True)
    cols=[v.strip() for v in next(reader)]
    if not all(cols) or len(set(cols))!=len(cols):
        raise ValueError("Confira os cabeçalhos vazios ou repetidos no CSV.")
    itens=[]
    for linha,row in enumerate(reader,2):
        if not any(v.strip() for v in row):
            continue
        if len(row)!=len(cols):
            raise ValueError(f"Linha {linha} tem quantidade diferente de colunas.")
        itens.append({k:{"valor":v,"origem":f"registro {linha} · {k}"} for k,v in zip(cols,row)})
    return {k:string(entrada,k) for k in ("fornecedor","referencia","documento")}|{"itens":itens}


def ler_fornecedor(a):
    arquivo=a.importar
    tipo=arquivo.suffix.lower()
    if tipo==".json":
        return leitura(arquivo)
    meta={"fornecedor":a.fornecedor,"referencia":a.referencia,"documento":arquivo.name}
    for k in ("fornecedor","referencia"):
        string(meta,k)
    if tipo==".csv":
        return ficha_csv({**meta,"csv":arquivo.read_text(encoding="utf-8-sig")})
    if tipo!=".xlsx":
        raise ValueError("Para este formato, o assistente deve preparar o JSON com as origens.")
    try:
        from openpyxl import load_workbook
        from openpyxl.utils import get_column_letter
    except ImportError:
        raise ValueError("Instale openpyxl para ler XLSX ou entregue a aba em CSV.")
    if a.cabecalho<1:
        raise ValueError("A linha do cabeçalho começa em 1.")
    livro=load_workbook(arquivo,read_only=True,data_only=True)
    try:
        aba=a.aba or (livro.sheetnames[0] if len(livro.sheetnames)==1 else None)
        if aba not in livro.sheetnames:
            raise ValueError("Escolha --aba entre: "+", ".join(livro.sheetnames))
        linhas=livro[aba].iter_rows(min_row=a.cabecalho)
        colunas=[str(c.value).strip() if c.value is not None else "" for c in next(linhas,())]
        nomes=[v for v in colunas if v]
        if not nomes or len(set(nomes))!=len(nomes):
            raise ValueError("Confira a linha de cabeçalho e nomes repetidos.")
        itens=[]
        for idx,linha in enumerate(linhas,a.cabecalho+1):
            item={}
            for j,cel in enumerate(linha):
                valor=cel.value
                if valor is None or not str(valor).strip():
                    continue
                if j>=len(colunas) or not colunas[j]:
                    raise ValueError(f"Valor sem cabeçalho em {aba}, linha {idx}.")
                if isinstance(valor,int) and re.fullmatch("0+",cel.number_format or ""):
                    valor=str(valor).zfill(len(cel.number_format))
                item[colunas[j]]={"valor":str(valor),"origem":f"{aba}!{get_column_letter(j+1)}{idx}"}
            if item:
                itens.append(item)
        return {**meta,"itens":itens}
    finally:
        livro.close()


def transformar(v,c):
    formato=c.get("formato")
    if formato=="maiusculas":
        return v.strip().upper()
    if formato=="minusculas":
        return v.strip().lower()
    return v.strip()


def importar(db,entrada):
    if "csv" in entrada:
        entrada=ficha_csv(entrada)
    fornecedor,ref,doc=[string(entrada,k) for k in ("fornecedor","referencia","documento")]
    itens=entrada.get("itens")
    if not isinstance(itens,list) or not itens:
        raise ValueError("Informe pelo menos um item.")
    digest=hashlib.sha256(json.dumps(entrada,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    existe=db.execute("SELECT id,hash FROM fichas WHERE fornecedor=? AND referencia=?",(fornecedor,ref)).fetchone()
    if existe:
        if existe[1]!=digest:
            raise Conflito("Essa referência já possui outra ficha. Use uma referência de revisão para manter as duas.")
        return existe[0]
    modelo=padrao(db)
    registros=[]
    for idx,item in enumerate(itens,1):
        if not isinstance(item,dict) or not item:
            raise ValueError(f"Item {idx} sem campos.")
        for k,v in item.items():
            if not k.strip() or not isinstance(v,dict) or not isinstance(v.get("valor"),str):
                raise ValueError(f"Item {idx}: cada coluna precisa de valor textual e origem.")
            string(v,"origem")
        campos={}
        for c in modelo["campos"]:
            nome=c["saida"]
            aliases={normal(s) for s in [nome,*c.get("fontes",[])]}
            matches=[(k,v) for k,v in item.items() if normal(k) in aliases and v["valor"].strip()]
            valores={v["valor"].strip() for _,v in matches}
            v=next(iter(valores)) if len(valores)==1 else ""
            fontes=" · ".join(f"{k}: {cel['valor']} ({cel['origem']})" for k,cel in matches)
            campo={"recebido":v,"evidencia":fontes,"valor":"","sugestao":""}
            if c.get("opcoes") and v:
                candidatos=[o["codigo"] for o in c["opcoes"] if normal(v) in
                            {normal(s) for s in [o["codigo"],o["descricao"],*o.get("aliases",[])]}]
                anterior=db.execute("SELECT codigo FROM vinculos WHERE fornecedor=? AND campo=? AND termo=?",
                                    (fornecedor,nome,normal(v))).fetchone()
                validos={o["codigo"] for o in c["opcoes"]}
                if anterior and anterior[0] in validos:
                    campo["sugestao"]=anterior[0]
                elif len(candidatos)==1:
                    campo["sugestao"]=candidatos[0]
            elif not c.get("opcoes"):
                campo["valor"]=transformar(v,c)
            campos[nome]=campo
        registros.append({"original":item,"campos":campos})
    corpo={"documento":doc,"padrao":modelo,"itens":registros,"historico":[evento("Ficha","Recebida"),evento("Agente","Campos preparados para conferência")]}
    return db.execute("INSERT INTO fichas(fornecedor,referencia,hash,etapa,versao,dados) VALUES(?,?,?,'Cadastro',1,?)",
                      (fornecedor,ref,digest,json.dumps(corpo))).lastrowid


def obter(db,id_):
    r=db.execute("SELECT fornecedor,referencia,etapa,versao,dados FROM fichas WHERE id=?",(id_,)).fetchone()
    if not r:
        raise ValueError("Ficha inexistente.")
    return dict(id=id_,fornecedor=r[0],referencia=r[1],etapa=r[2],versao=r[3],**json.loads(r[4]))


def revisar(db,id_,req):
    f=obter(db,id_)
    etapa=f["etapa"]
    acao=req.get("acao")
    if f["versao"]!=req.get("versao"):
        raise Conflito("A ficha mudou em outra janela. Reabra a versão atual.")
    if etapa=="ERP" or acao not in ("salvar","avancar","voltar"):
        raise ValueError("Ação indisponível nesta fila.")
    atual=ETAPAS.index(etapa)
    if acao=="voltar" and atual==0:
        raise ValueError("Cadastro já é a primeira revisão.")
    linhas=req.get("valores")
    if not isinstance(linhas,list) or len(linhas)!=len(f["itens"]):
        raise ValueError("Revise todos os itens da ficha.")
    for idx,(i,valores) in enumerate(zip(f["itens"],linhas),1):
        for c in f["padrao"]["campos"]:
            if c["etapa"]!=etapa:
                continue
            nome=c["saida"]
            if not isinstance(valores.get(nome),str):
                raise ValueError(f"Item {idx}: campo ausente {nome}.")
            v=valores[nome].strip()
            if c.get("opcoes"):
                if v and v not in {o["codigo"] for o in c["opcoes"]}:
                    raise ValueError("Código interno desconhecido em "+nome)
            else:
                v=transformar(v,c)
            if acao=="avancar":
                if c["obrigatorio"] and not v:
                    raise ValueError(f"Item {idx}: preencha {nome} para avançar.")
                if v and c.get("digitos") and not re.fullmatch(r"[0-9]{%d}"%c["digitos"],v):
                    raise ValueError(f"Item {idx}: confira os {c['digitos']} dígitos de {nome}.")
                origem=i["campos"][nome]["recebido"]
                if c.get("opcoes") and origem and v:
                    db.execute("INSERT OR REPLACE INTO vinculos VALUES(?,?,?,?)",(f["fornecedor"],nome,normal(origem),v))
            i["campos"][nome]["valor"]=v
    proxima=ETAPAS[atual+{"salvar":0,"avancar":1,"voltar":-1}[acao]]
    f["historico"].append(evento(etapa,{"salvar":"Rascunho salvo","avancar":"Revisada → "+proxima,"voltar":"Devolvida → "+proxima}[acao]))
    corpo={k:f[k] for k in ("documento","padrao","itens","historico")}
    db.execute("UPDATE fichas SET etapa=?,versao=versao+1,dados=? WHERE id=?",(proxima,json.dumps(corpo),id_))
    return id_


def exportar(f):
    if f["etapa"]!="ERP":
        raise ValueError("Conclua as revisões antes de exportar.")
    out=io.StringIO(newline="")
    w=csv.writer(out,delimiter=f["padrao"]["separador"])
    nomes=[c["saida"] for c in f["padrao"]["campos"]]
    w.writerow(nomes)
    w.writerows([i["campos"][k]["valor"] for k in nomes] for i in f["itens"])
    return out.getvalue().encode("utf-8-sig")


def servidor(path,rede,porta):
    class Local(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass
        def resposta(self,conteudo,tipo,status=200,download=None):
            self.send_response(status)
            self.send_header("Content-Type",tipo)
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Length",str(len(conteudo)))
            if download:
                self.send_header("Content-Disposition",f'attachment; filename="{download}"')
            self.end_headers()
            self.wfile.write(conteudo)
        def atender(self,post):
            caminho=urlsplit(self.path).path
            try:
                host="127.0.0.1:"+str(self.server.server_port)
                if self.headers.get("Host")!=host or (post and self.headers.get("Origin") not in (None,"http://"+host)):
                    raise ValueError("Use o endereço local mostrado pelo aplicativo.")
                req={}
                if post:
                    tamanho=int(self.headers.get("Content-Length","0"))
                    if self.headers.get_content_type()!="application/json" or not 0<tamanho<=16*1024*1024:
                        raise ValueError("Envie JSON de até 16 MB.")
                    req=json.loads(self.rfile.read(tamanho))
                    if not isinstance(req,dict):
                        raise ValueError("Envie um objeto.")
                with sqlite3.connect(path,timeout=15) as db:
                    if post:
                        db.execute("BEGIN IMMEDIATE")
                    rota=re.fullmatch(r"/fichas/(\d+)(/exportar)?",caminho)
                    if not post and caminho=="/":
                        pagina=aplicar((PASTA/"central.html").read_text(encoding="utf-8").replace("__REDE__",validar_rede(rede)),rede)
                        return self.resposta(pagina.encode(),"text/html; charset=utf-8")
                    if not post and caminho=="/dados":
                        rows=db.execute("SELECT id,fornecedor,referencia,etapa,versao FROM fichas ORDER BY id DESC")
                        res={"padrao":padrao(db),"fichas":[dict(zip(("id","fornecedor","referencia","etapa","versao"),r)) for r in rows]}
                    elif post and caminho=="/padrao":
                        db.execute("INSERT OR REPLACE INTO padrao VALUES(1,?)",(json.dumps(verificar_padrao(req)),))
                        res={"ok":True}
                    elif post and caminho=="/importar":
                        res={"id":importar(db,req)}
                    elif rota:
                        id_=int(rota[1])
                        if rota[2] and not post:
                            return self.resposta(exportar(obter(db,id_)),"text/csv; charset=utf-8",download=f"cadastro-{id_}.csv")
                        if rota[2]:
                            raise ValueError("Use a opção Exportar.")
                        if post:
                            revisar(db,id_,req)
                        res=obter(db,id_)
                    else:
                        return self.resposta(b"","text/plain",404)
                self.resposta(json.dumps(res).encode(),"application/json")
            except (ValueError,KeyError,TypeError,AttributeError,csv.Error,sqlite3.Error) as exc:
                self.resposta(json.dumps({"erro":str(exc)}).encode(),"application/json",409 if isinstance(exc,Conflito) else 400)
        def do_GET(self):
            self.atender(False)
        def do_POST(self):
            self.atender(True)
    with ThreadingHTTPServer(("127.0.0.1",porta),Local) as http:
        print(f"http://127.0.0.1:{http.server_port}/",flush=True)
        http.serve_forever()


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    g=cli.add_mutually_exclusive_group(required=True)
    g.add_argument("--rede")
    g.add_argument("--demo",action="store_true")
    cli.add_argument("--importar",type=Path,help="CSV, XLSX tabular ou JSON preparado pelo agente")
    cli.add_argument("--fornecedor",help="Fornecedor da ficha tabular")
    cli.add_argument("--referencia",help="Referência da ficha tabular")
    cli.add_argument("--aba",help="Aba de produtos do XLSX")
    cli.add_argument("--cabecalho",type=int,default=1,help="Linha dos títulos das colunas no XLSX")
    cli.add_argument("--padrao",type=Path)
    cli.add_argument("--servir",action="store_true")
    cli.add_argument("--porta",type=int,default=0)
    a=cli.parse_args()
    try:
        rede="demonstracao" if a.demo else validar_rede(a.rede)
        if not a.demo and rede=="demonstracao":
            raise ValueError("Identificador reservado para a demonstração.")
        path=PASTA/"local"/rede/"cadastros.sqlite"
        inicializar(path)
        with sqlite3.connect(path) as db:
            db.execute("BEGIN IMMEDIATE")
            if a.padrao:
                db.execute("INSERT OR REPLACE INTO padrao VALUES(1,?)",(json.dumps(verificar_padrao(leitura(a.padrao))),))
            if a.demo:
                db.execute("INSERT OR IGNORE INTO padrao VALUES(1,?)",(json.dumps(leitura(PASTA/"padrao-exemplo.json")),))
                importar(db,leitura(PASTA/"ficha-exemplo.json"))
            if a.importar:
                print("Ficha",importar(db,ler_fornecedor(a)))
        if a.servir or not (a.importar or a.padrao):
            servidor(path,rede,a.porta)
    except (OSError,ValueError,KeyError,AttributeError,TypeError,sqlite3.Error) as exc:
        cli.exit(1,f"{exc}\n")


if __name__=="__main__":
    main()
