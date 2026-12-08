"""Consulta o índice do clone e extrai o texto de uma norma pela revisão."""
import argparse
import subprocess
from pathlib import Path

PASTA = Path(__file__).resolve().parent
BASE = PASTA / "base_local"
ORIGEM = "https://github.com/ctresb/leis.git"
REVISAO = "c9f21b4ab11aa0d7ca6fe861d75028e94219c2d6"
AREAS = {"federal", "estaduais", "municipais", "reguladores", "tratados", "jurisprudencia"}


def git(*args):
    return subprocess.check_output(["git", "-C", str(BASE), *args])


def indice():
    caminhos = git("ls-tree", "-r", "--name-only", "-z", REVISAO).decode().split("\0")
    return [p for p in caminhos if p == "constituicao.md" or
            (p.endswith(".md") and p.split("/")[0] in AREAS and
             all(not s.startswith(("_", ".")) and s != "fonte" for s in p.split("/")))]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    grupo = cli.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--buscar", help="Parte do caminho, por exemplo lei-8078-")
    grupo.add_argument("--extrair", help="Caminho exato apresentado na busca")
    args = cli.parse_args()
    if not (BASE / ".git").is_dir():
        BASE.mkdir(exist_ok=True)
        git("init", "-q")
        git("remote", "add", "origin", ORIGEM)
        git("config", "remote.origin.promisor", "true")
        git("config", "remote.origin.partialclonefilter", "blob:none")
    referencias = git("for-each-ref", "--format=%(objectname)").decode().splitlines()
    if REVISAO not in referencias:
        git("fetch", "--no-tags", "--depth=1", "--filter=blob:none", "origin",
            REVISAO + ":refs/acervo/base")
    caminhos = indice()
    if args.buscar is not None:
        for p in caminhos:
            if args.buscar.casefold() in p.casefold():
                print(p)
    else:
        if args.extrair not in caminhos:
            cli.error("Escolha um caminho exato do índice de normas.")
        texto = git("show", REVISAO + ":" + args.extrair)
        destino = PASTA / "local" / REVISAO[:12] / args.extrair
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(texto)
        print(destino)


if __name__ == "__main__":
    main()
