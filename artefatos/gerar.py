"""Gera um relatório local em HTML e uma versão editável em Markdown."""
import argparse
import json
import os
import sys
from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile

PASTA = Path(__file__).resolve().parent
sys.path.insert(0, str(PASTA.parent))
from identidade_visual import aplicar, validar_rede


def validar(doc):
    for chave in ("titulo", "periodo", "fonte", "leitura"):
        if not isinstance(doc.get(chave), str) or not doc[chave].strip():
            raise ValueError(f"Informe {chave}.")
    colunas = doc.get("colunas")
    if not isinstance(colunas, list) or not colunas or not all(isinstance(c, str) and c.strip() for c in colunas):
        raise ValueError("Informe os títulos das colunas.")
    if not isinstance(doc.get("linhas"), list):
        raise ValueError("Informe a lista de linhas.")
    for linha in doc["linhas"]:
        if not isinstance(linha, list) or len(linha) != len(colunas) or not all(isinstance(v, str) for v in linha):
            raise ValueError("Cada linha precisa de um texto por coluna.")


def markdown(valor):
    # Preserva cada valor como texto, inclusive em tabelas renderizadas.
    valor = escape(valor).replace("\\", "\\\\")
    for caractere in "|*_`[]#!~":
        valor = valor.replace(caractere, "\\" + caractere)
    return " ".join(valor.splitlines())


def gravar(arquivo, conteudo):
    with NamedTemporaryFile("w", dir=arquivo.parent, encoding="utf-8", delete=False) as f:
        temp = Path(f.name)
        try:
            f.write(conteudo)
            f.close()
            os.replace(temp, arquivo)
        finally:
            temp.unlink(missing_ok=True)


def gerar(doc, rede, nome):
    validar(doc)
    pasta = PASTA / "local" / validar_rede(rede) / validar_rede(nome)
    e = {k: escape(doc[k]) for k in ("titulo", "periodo", "fonte", "leitura")}
    cab = "".join(f"<th scope='col'>{escape(c)}</th>" for c in doc["colunas"])
    corpo = "".join("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in linha) + "</tr>" for linha in doc["linhas"])
    html = f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e['titulo']}</title><style>*{{box-sizing:border-box}}body{{margin:0;background:#fafafa;color:#182823;font:1rem/1.55 system-ui,sans-serif}}
header,main{{padding:1.5rem max(5vw,calc((100vw - 68rem)/2))}}header{{background:#184d42;color:white}}h1{{line-height:1.15}}.tabela{{overflow-x:auto}}
table{{width:100%;border-collapse:collapse}}td,th{{padding:.7rem;text-align:left;border-bottom:1px solid #ccd4cf}}th{{background:#edf2ef}}
@media print{{header,main{{padding:1rem 0}}header{{color:black;background:white}}.tabela{{overflow:visible}}}}</style>
<header><h1>{e['titulo']}</h1><p>{e['periodo']}</p></header><main><p>{e['leitura']}</p><div class="tabela"><table>
<thead><tr>{cab}</tr></thead><tbody>{corpo}</tbody></table></div><p>Fonte · {e['fonte']}</p></main></html>"""
    linhas = [doc["colunas"], ["---"] * len(doc["colunas"]), *doc["linhas"]]
    tabela = "\n".join("| " + " | ".join(map(markdown, linha)) + " |" for linha in linhas)
    md = f"# {markdown(doc['titulo'])}\n\n{markdown(doc['periodo'])}\n\n{markdown(doc['leitura'])}\n\n{tabela}\n\nFonte · {markdown(doc['fonte'])}\n"
    html = aplicar(html, rede)
    pasta.mkdir(exist_ok=True, parents=True)
    gravar(pasta / "relatorio.md", md)
    gravar(pasta / "relatorio.html", html)
    return pasta / "relatorio.html"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("entrada", type=Path)
    cli.add_argument("--rede", required=True)
    cli.add_argument("--nome", required=True, help="Identificador da entrega, como reuniao-semanal")
    args = cli.parse_args()
    try:
        print(gerar(json.loads(args.entrada.read_text(encoding="utf-8-sig")), args.rede, args.nome))
    except (ValueError, OSError, TypeError, AttributeError) as exc:
        cli.exit(1, f"Revise o arquivo de entrada. {exc}\n")
