"""Execute uma frente sobre um recorte local ou sobre o exemplo fictício."""
import argparse
import hashlib
import importlib
import json
import math
import os
import re
import sqlite3
import tempfile
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0,str(RAIZ.parent))
from identidade_visual import aplicar

FRENTES = ("analise_de_dados", "gerenciamento_por_categoria", "planograma", "pricing")


def numero(d, k, minimo=None):
    v = d.get(k)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise ValueError(f"{k}: informe um número finito.")
    if minimo is not None and v < minimo:
        raise ValueError(f"{k}: valor abaixo de {minimo}.")
    return v


def positivo(d, k):
    n = numero(d, k, 0)
    if n == 0:
        raise ValueError(f"{k} precisa ser positivo.")
    return n


def inteiro(d, k, minimo=1):
    n = numero(d, k, minimo)
    if int(n) != n:
        raise ValueError(f"{k} precisa ser inteiro.")
    return int(n)


def texto(d, k):
    t = d.get(k)
    if not isinstance(t, str) or not t.strip():
        raise ValueError(f"Preencha {k} com texto.")
    return t.strip()


def lista(d, k):
    itens = d.get(k)
    if not isinstance(itens, list) or not itens or not all(isinstance(x, dict) for x in itens):
        raise ValueError(f"{k}: esperada lista de registros não vazia.")
    return itens


def unicos(itens, *campos):
    chaves = [tuple(texto(item, k) for k in campos) for item in itens]
    if len(set(chaves)) != len(chaves):
        raise ValueError("Chave duplicada: " + ", ".join(campos))


def fmt(v, casas=2):
    if v is None:
        return "s/d"
    return f"{v:,.{casas}f}".translate(str.maketrans(",.", ".,"))
    

def rs(v):
    return "s/d" if v is None else "R$ " + fmt(v)


def percentual(n, d):
    return fmt(100*n/d, 1)+"%" if d > 0 else "s/d"


def tabela(titulo, colunas, linhas):
    return {"titulo":titulo, "colunas":colunas, "linhas":linhas}


def publicar(destino, conteudo):
    with tempfile.NamedTemporaryFile("w",encoding="utf-8",dir=destino.parent,delete=False) as f:
        temp = Path(f.name)
        try:
            f.write(conteudo)
        except BaseException:
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp,destino)
    finally:
        temp.unlink(missing_ok=True)


def atualizar(pasta, nome_rede, frente, dados, tabelas, revisao):
    pasta.mkdir(parents=True,exist_ok=True)
    layout = pasta / "layout.html"
    modelo = (layout if layout.is_file() else RAIZ/"plataforma.template.html").read_text(encoding="utf-8")
    if modelo.count("__PLATAFORMA__") != 1:
        raise ValueError("O layout precisa conter exatamente um marcador __PLATAFORMA__.")
    db=sqlite3.connect(pasta/"historico.sqlite", timeout=45)
    try:
        db.executescript("""
          CREATE TABLE IF NOT EXISTS versoes(id INTEGER PRIMARY KEY, hash TEXT UNIQUE, recorte TEXT,
            dados TEXT, tabelas TEXT, criado TEXT DEFAULT CURRENT_TIMESTAMP);
          CREATE TABLE IF NOT EXISTS perfil(id INTEGER PRIMARY KEY CHECK (id=1), nome TEXT);
        """)
        with db:
            db.execute("BEGIN IMMEDIATE")
            if nome_rede:
                db.execute("INSERT OR REPLACE INTO perfil VALUES(1,?)",(nome_rede,))
            db.execute("INSERT OR IGNORE INTO versoes(hash,recorte,dados,tabelas) VALUES(?,?,?,?)",
                       (revisao,texto(dados,"recorte"),json.dumps(dados,ensure_ascii=False),json.dumps(tabelas,ensure_ascii=False)))
        # Reconstrua com a última revisão persistida, inclusive após interrupção ou importação concorrente.
        with db:
            db.execute("BEGIN IMMEDIATE")
            nome = db.execute("SELECT nome FROM perfil WHERE id=1").fetchone()
            versoes=[]
            for hash_,recorte,bruto,tabs,criado in db.execute("SELECT hash,recorte,dados,tabelas,criado FROM versoes ORDER BY id DESC"):
                dados_revisao=json.loads(bruto)
                ficha=[]
                if frente=="pricing":
                    ficha=[{k:i[k] for k in ("loja","sku","preco_atual","unidades_base","custo_variavel_unitario","taxa_variavel","margem_minima")} for i in dados_revisao["itens"] if all(i.get(k) is not None for k in ("preco_atual","unidades_base","custo_variavel_unitario","taxa_variavel","margem_minima"))]
                versoes.append({"hash":hash_,"recorte":recorte,"criado":criado,"tabelas":json.loads(tabs),"ficha":ficha,"leitura":dados_revisao.get("leitura","")})
            base={"rede":nome[0] if nome else pasta.name,"frente":frente,"versoes":versoes}
            pagina=modelo.replace("__PLATAFORMA__",json.dumps(base,ensure_ascii=False).replace("<","\\u003c"))
            publicar(pasta/"plataforma.html",aplicar(pagina,pasta.name))
    finally:
        db.close()
    return pasta/"plataforma.html"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frente",choices=FRENTES)
    args=parser.add_mutually_exclusive_group(required=True)
    args.add_argument("--entrada",type=Path)
    args.add_argument("--demo",action="store_true")
    parser.add_argument("--rede",help="Identificador local estável, como mercado-exemplo")
    parser.add_argument("--nome",help="Nome que deve aparecer na plataforma desta rede")
    opt=parser.parse_args()
    if opt.demo and (opt.rede or opt.nome):
        parser.error("A demonstração usa um espaço separado das redes.")
    if not opt.demo and (not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",opt.rede or "") or opt.rede=="demonstracao"):
        parser.error("Informe --rede com letras minúsculas, números e hífens. demonstracao é reservado.")
    pasta=RAIZ/opt.frente
    motor=importlib.import_module(opt.frente+".calculo")
    try:
        raw=(pasta/"exemplo.json" if opt.demo else opt.entrada).read_bytes()
        dados=json.loads(raw)
        if not isinstance(dados,dict):
            raise ValueError("A entrada deve ser um objeto JSON.")
        texto(dados,"recorte")
        if not isinstance(dados.get("leitura",""),str):
            raise ValueError("leitura deve ser um parecer em texto.")
        tabelas=motor.analisar(dados)
        for extra in dados.get("quadros_da_rede", []):
            titulo=texto(extra,"titulo")
            cols, linhas=extra.get("colunas"),extra.get("linhas")
            if not isinstance(cols,list) or not cols or not all(isinstance(k,str) for k in cols):
                raise ValueError("quadros_da_rede: informe os nomes das colunas.")
            if not isinstance(linhas,list) or not all(isinstance(r,list) and len(r)==len(cols) and all(isinstance(c,(str,int,float)) for c in r) for r in linhas):
                raise ValueError("quadros_da_rede: número de valores diferente das colunas ou célula inválida.")
            tabelas.append(tabela(titulo,cols,linhas))
        canon=json.dumps(dados,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()
        identificador=hashlib.sha256(canon+(pasta/"calculo.py").read_bytes()+Path(__file__).read_bytes()).hexdigest()[:16]
        destino=pasta/"local"/("demonstracao" if opt.demo else opt.rede)
        print(atualizar(destino,"Rede fictícia · Demonstração" if opt.demo else opt.nome,opt.frente,dados,tabelas,identificador))
    except (sqlite3.Error, OSError, ValueError, TypeError, OverflowError, KeyError) as exc:
        parser.exit(1,f"Não foi possível gerar o relatório: {exc}\n")


if __name__=="__main__":
    main()
