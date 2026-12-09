"""Analise fichas técnicas locais de compras e imprima o parecer em JSON."""

import argparse
import json
from decimal import Decimal, DecimalException
from pathlib import Path

from acougue import cortes
from flv import perdas
from padaria import receitas


def ler(caminho):
    with caminho.open(encoding="utf-8-sig") as arquivo:
        ficha = json.load(arquivo, parse_float=Decimal)
    if not isinstance(ficha, dict):
        raise ValueError(f"Confira o objeto principal em {caminho.name}.")
    return ficha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="area", required=True)
    for nome in ("flv", "acougue", "padaria"):
        comando = sub.add_parser(nome)
        comando.add_argument("ficha", type=Path)
        if nome == "acougue":
            comando.add_argument("--catalogo", type=Path, required=True)
    args = parser.parse_args()
    try:
        ficha = ler(args.ficha)
        if args.area == "acougue":
            resultado = cortes.analisar(ficha, ler(args.catalogo))
        elif args.area == "flv":
            resultado = perdas.analisar(ficha)
        else:
            resultado = receitas.analisar(ficha)
    except (OSError, ValueError, DecimalException) as exc:
        parser.exit(1, f"Confira a ficha: {exc}\n")
    print(
        json.dumps(
            resultado, ensure_ascii=False, indent=2, default=lambda n: format(n, "f")
        )
    )


if __name__ == "__main__":
    main()
