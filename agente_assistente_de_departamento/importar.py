"""Importe fatos diários e abra local/painel.html no navegador."""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import sqlite3
import sys
import tempfile
import unicodedata
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zipfile import BadZipFile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from identidade_visual import aplicar, validar_rede

ALIASES = {
    "data": ["dia", "data venda", "data movimento"],
    "loja": ["filial", "unidade loja"],
    "sku": ["codigo produto", "cod produto", "codigo sku"],
    "produto": ["descricao", "descricao produto", "nome produto"],
    "venda": ["venda liquida", "vendas liquidas", "receita liquida"],
    "cmv": ["custo total vendido", "custo mercadoria vendida"],
    "perda": ["perda rs", "perdas rs"], "meta": ["meta venda", "meta vendas"],
    "grupo": ["categoria", "familia"], "quantidade": ["qtd vendida", "quantidade vendida"],
    "unidade": ["un", "unidade medida"], "departamento": ["depto", "departamento"],
}
REQUIRED = {"data", "loja", "sku", "venda"}
KEY = ("data", "loja", "sku")


def normalizar(valor):
    ascii_text = unicodedata.normalize("NFKD", str(valor)).encode("ascii", "ignore").decode()
    return " ".join(re.findall(r"[a-z0-9]+", ascii_text.lower()))


def ler_tabela(raw, formato, aba):
    if formato == ".xlsx":
        try:
            from openpyxl import load_workbook
        except ImportError:
            raise ValueError("Para XLSX, instale openpyxl no ambiente Python ou exporte a aba como CSV.")
        wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        try:
            if aba is None and len(wb.worksheets) != 1:
                raise ValueError("Escolha a aba com --aba. Disponíveis: " + ", ".join(wb.sheetnames))
            if aba is not None and aba not in wb.sheetnames:
                raise ValueError("Aba inexistente. Disponíveis: " + ", ".join(wb.sheetnames))
            yield from (wb[aba] if aba else wb.worksheets[0]).values
        finally:
            wb.close()
        return
    if formato != ".csv":
        raise ValueError("Use CSV ou XLSX. Para outros layouts, siga o mapeamento do AGENTS.md.")
    if aba:
        raise ValueError("--aba se aplica a XLSX.")
    try:
        texto = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = raw.decode("cp1252")
    dialect = csv.Sniffer().sniff(texto.splitlines()[0], delimiters=";,\t")
    yield from csv.reader(io.StringIO(texto, newline=""), dialect)


def dia(valor):
    if isinstance(valor, datetime):
        return valor.date().isoformat()
    if isinstance(valor, date):
        return valor.isoformat()
    for pattern in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(str(valor).strip(), pattern).date().isoformat()
        except ValueError:
            continue
    raise ValueError("data inválida. Use AAAA-MM-DD ou DD/MM/AAAA.")


def numero(valor, monetario):
    if valor is None or str(valor).strip() == "":
        return None
    s = str(valor).strip().removeprefix("R$").strip()
    if "," in s:
        if not re.fullmatch(r"[+-]?(?:\d+|\d{1,3}(?:\.\d{3})+),\d+", s):
            raise ValueError(f"número inválido: {valor}")
        s = s.replace(".", "").replace(",", ".")
    if not re.fullmatch(r"[+-]?\d+(?:\.\d+)?", s):
        raise ValueError(f"número inválido: {valor}")
    n = Decimal(s)
    if monetario:
        if n != n.quantize(Decimal("0.01")):
            raise ValueError(f"valor monetário precisa de centavos inequívocos: {valor}")
        return int(n * 100)
    return float(n)


TOTAL_LOJA = "__TOTAL_DA_LOJA__"


def preparar(raw, formato, aba, pasta, total_loja=False):
    if not raw.strip():
        raise ValueError("Arquivo vazio.")
    linhas = ler_tabela(raw, formato, aba)
    lookup = {normalizar(v): k for k, vals in ALIASES.items() for v in [k, *vals]}
    campos = [lookup.get(normalizar(v), normalizar(v)) if v is not None else ""
              for v in next(linhas, ())]
    obrigatorios = REQUIRED - {"sku"} if total_loja else REQUIRED
    if total_loja and any(k in campos for k in ("sku", "produto", "grupo")):
        raise ValueError("O total por loja exige uma linha consolidada por dia e loja, sem SKU ou família.")
    faltam = obrigatorios - set(campos)
    if faltam:
        raise ValueError("Campos ausentes: " + ", ".join(sorted(faltam)) + ". Confira o cabeçalho e o mapeamento.")
    ativos = [k for k in campos if k]
    if len(set(ativos)) != len(ativos):
        raise ValueError("Dois cabeçalhos representam o mesmo campo.")
    registros = {}
    for idx, linha in enumerate(linhas, 2):
        if all(v is None or not str(v).strip() for v in linha):
            continue
        try:
            if any(v is not None and str(v).strip() for j,v in enumerate(linha) if j >= len(campos) or not campos[j]):
                raise ValueError("valor sem cabeçalho")
            d = {k: str(v).strip() for k, v in zip(campos, linha) if k and v is not None and str(v).strip()}
            if not obrigatorios <= d.keys():
                raise ValueError("chave ou venda em branco")
            if "departamento" in d and normalizar(d["departamento"]) != normalizar(pasta):
                raise ValueError("departamento diferente do destino")
            data = dia(linha[campos.index("data")])
            if not total_loja and d["sku"] == TOTAL_LOJA:
                raise ValueError("código reservado ao consolidado por loja")
            sku = TOTAL_LOJA if total_loja else d["sku"]
            chave = (data, d["loja"], sku)
            if chave in registros:
                raise ValueError("dia, loja e SKU repetidos no arquivo; confira o nível das linhas")
            payload = {**dict(zip(KEY, chave)), "produto": d.get("produto",sku), "nivel": "loja" if total_loja else "sku",
                       "grupo": d.get("grupo","Sem grupo"), "unidade": d.get("unidade")}
            for k in ("venda","cmv","perda","meta","quantidade"):
                payload[k] = numero(d.get(k), k != "quantidade")
            payload["extras"] = {k:v for k,v in d.items() if k not in ALIASES}
            contagens = [d.get(k) for k in ("checagens elegiveis", "checagens em falta")]
            if any(contagens):
                if not all(re.fullmatch(r"[0-9]{1,12}", v or "") for v in contagens):
                    raise ValueError("informe as duas contagens de checagens como inteiros não negativos")
                if int(contagens[1]) > int(contagens[0]):
                    raise ValueError("faltas excedem o número de checagens elegíveis")
            registros[chave] = json.dumps(payload, sort_keys=True, ensure_ascii=False, allow_nan=False)
        except (ValueError, InvalidOperation) as e:
            raise ValueError(f"Linha {idx}: {e}") from e
    if not registros:
        raise ValueError("Nenhuma linha de dados.")
    return registros


def abrir(pasta):
    db = sqlite3.connect(pasta / "historico.sqlite", timeout=45)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS fatos(data TEXT, loja TEXT, sku TEXT, conteudo TEXT NOT NULL,
          PRIMARY KEY(data, loja, sku));
        CREATE TABLE IF NOT EXISTS cargas(id INTEGER PRIMARY KEY, hash TEXT UNIQUE, arquivo TEXT,
          momento TEXT DEFAULT CURRENT_TIMESTAMP, novas INTEGER, corrigidas INTEGER, iguais INTEGER);
        CREATE TABLE IF NOT EXISTS parecer(versao INTEGER PRIMARY KEY, texto TEXT NOT NULL);
    """)
    return db


def gravar(db, registros, digest, arquivo, corrigir):
    with db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT 1 FROM cargas WHERE hash=?", (digest,)).fetchone():
            return "Arquivo já importado. Histórico preservado."
        for data, loja in {(k[0], k[1]) for k in registros}:
            total = (data, loja, TOTAL_LOJA) in registros
            comparador = "!=" if total else "="
            mistura = db.execute(f"SELECT 1 FROM fatos WHERE data=? AND loja=? AND sku {comparador} ? LIMIT 1",
                                 (data, loja, TOTAL_LOJA)).fetchone()
            if mistura:
                raise ValueError(f"{data}, {loja}: já há dados em outro nível (loja ou SKU). Confira a cobertura.")
        novas = iguais = corrigidas = 0
        for chave, conteudo in registros.items():
            anterior = db.execute("SELECT conteudo FROM fatos WHERE data=? AND loja=? AND sku=?", chave).fetchone()
            if anterior and anterior[0] == conteudo:
                iguais += 1
                continue
            if anterior and not corrigir:
                raise ValueError(f"Conflito em {chave}. Confira as duas versões antes de usar --corrigir.")
            if anterior:
                corrigidas += 1
            else:
                novas += 1
            db.execute("INSERT OR REPLACE INTO fatos VALUES (?,?,?,?)", (*chave,conteudo))
        db.execute("INSERT INTO cargas(hash,arquivo,novas,corrigidas,iguais) VALUES(?,?,?,?,?)",
                   (digest,arquivo,novas,corrigidas,iguais))
    return f"{novas} novas · {corrigidas} corrigidas · {iguais} iguais."


def renderizar(db, pasta, skill, parecer=None, versao_esperada=None, rede=None):
    # Uma segunda importação pode terminar durante a leitura. Serialize também a publicação do painel.
    with db:
        db.execute("BEGIN IMMEDIATE")
        fatos = [json.loads(r[0]) for r in db.execute("SELECT conteudo FROM fatos ORDER BY data,loja,sku")]
        if not fatos:
            raise ValueError("Importe a primeira base para gerar o painel.")
        versao = db.execute("SELECT max(id) FROM cargas WHERE novas+corrigidas>0").fetchone()[0]
        if parecer and versao != versao_esperada:
            raise ValueError(f"O parecer se refere à revisão {versao_esperada}, mas a base está na {versao}. Reavalie os dados.")
        if parecer:
            db.execute("INSERT OR REPLACE INTO parecer VALUES(?,?)",(versao,parecer))
        nota = db.execute("SELECT texto FROM parecer WHERE versao=?",(versao,)).fetchone()
        cargas = db.execute("SELECT arquivo,momento,novas,corrigidas,iguais FROM cargas ORDER BY id DESC LIMIT 10").fetchall()
        body = skill.read_text(encoding="utf-8")
        titulo = re.search(r"^# (.+)$",body,re.M)
        pergunta = re.search(r"^## Pergunta do comprador\s*\n([^\n]+)",body,re.M)
        dados = {"titulo": titulo[1] if titulo else skill.parent.name, "fatos": fatos, "cargas": cargas,
                 "pergunta": pergunta[1] if pergunta else "", "parecer": nota[0] if nota else ""}
        html = (ROOT / "painel.template.html").read_text(encoding="utf-8")
        html = html.replace("__BASE_LOCAL__",json.dumps(dados, ensure_ascii=False).replace("<","\\u003c"))
        with tempfile.NamedTemporaryFile(mode="w",dir=pasta,encoding="utf-8",delete=False) as f:
            tmp = Path(f.name)
            try:
                f.write(aplicar(html,rede))
            except BaseException:
                tmp.unlink(missing_ok=True)
                raise
        try:
            os.replace(tmp,pasta / "painel.html")
        finally:
            tmp.unlink(missing_ok=True)
    return versao


def criar_especialista(pasta, nome):
    if pasta.exists() or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", pasta.name) or len(pasta.name)>64:
        raise ValueError("Escolha um nome de departamento distinto e de até 64 caracteres.")
    titulo = " ".join(nome.split())
    if len(titulo)>80 or not re.fullmatch(r"[\w -]+",titulo):
        raise ValueError("Use letras, números, espaços e hífens no nome do departamento.")
    texto = f"""---
name: {pasta.name}
description: Analisa o desempenho de {titulo} com os dados e critérios fornecidos pelo comprador.
---

# {titulo}

## Pergunta do comprador

Quais lojas ou famílias mais explicam a mudança nas vendas de {titulo}?

Aplique o [roteiro do analista comercial](../analista_comercial.md) para margem, perdas, ruptura e mercado de {titulo}. Siga o [orquestrador](../AGENTS.md). Compare períodos de mesma cobertura e quantifique as contribuições com os campos recebidos. Ao cadastrar a área, personalize esta pergunta, os recortes, o cálculo e a decisão de compra com o gestor. Use apenas conceitos e nomes públicos de campos na skill. Guarde fatos da operação e o parecer em `local/`.
"""
    pasta.mkdir()
    (pasta / "SKILL.md").write_text(texto, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("departamento", help="Nome ou pasta do departamento")
    parser.add_argument("arquivo", nargs="?", type=Path)
    parser.add_argument("--aba")
    parser.add_argument("--total-loja",action="store_true",help="Uma linha consolidada por loja e dia")
    parser.add_argument("--criar",action="store_true",help="Cria um departamento a partir do primeiro arquivo válido")
    parser.add_argument("--corrigir", action="store_true", help="Substitui somente as chaves conflitantes do arquivo")
    parser.add_argument("--validar", action="store_true", help="Valida arquivo sem gravar")
    parser.add_argument("--parecer",type=Path,help="Texto da análise desta versão da base")
    parser.add_argument("--revisao",type=int,help="Revisão da base consultada para escrever o parecer")
    parser.add_argument("--rede", help="Identidade e histórico próprios desta empresa")
    args = parser.parse_args()
    if args.parecer and (args.revisao is None or args.arquivo):
        parser.error("Anexe o parecer após a carga, informando --revisao.")
    folder = ROOT / normalizar(args.departamento).replace(" ","-")
    skill = folder / "SKILL.md"
    if args.criar and (not args.arquivo or args.validar):
        parser.error("--criar requer um arquivo para importar.")
    if not skill.is_file() and not args.criar:
        parser.error("Departamento ausente. Siga a criação de departamento descrita no AGENTS.md.")
    try:
        if args.rede:
            validar_rede(args.rede)
        if args.validar and not args.arquivo:
            raise ValueError("--validar requer um arquivo.")
        if args.arquivo:
            raw = args.arquivo.read_bytes()
            registros = preparar(raw,args.arquivo.suffix.lower(),args.aba,folder.name,args.total_loja)
            datas = [k[0] for k in registros]
            total = sum(json.loads(v)["venda"] for v in registros.values())
            print(f"{len(registros)} linhas válidas · {min(datas)} a {max(datas)} · venda líquida: {Decimal(total)/100:.2f} BRL")
            if args.validar:
                return
        nota = args.parecer.read_text(encoding="utf-8").strip() if args.parecer else None
        if not skill.is_file() and args.criar:
            criar_especialista(folder,args.departamento)
        local = folder / "local"
        if args.rede:
            local = local / args.rede
        local.mkdir(parents=True,exist_ok=True)
        db = abrir(local)
        try:
            if args.arquivo:
                digest = hashlib.sha256(raw + b"\x00" + (args.aba or "").encode()).hexdigest()
                print(gravar(db,registros,digest,args.arquivo.name,args.corrigir))
            versao = renderizar(db, local, skill, nota, args.revisao,args.rede)
            print(f"Revisão da base: {versao}")
        finally:
            db.close()
        print(local / "painel.html")
    except (OSError, ValueError, csv.Error, sqlite3.Error, IndexError, BadZipFile) as exc:
        parser.exit(1,f"Importação: {exc}\n")


if __name__ == "__main__":
    main()
