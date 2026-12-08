"""Entrada comum para os exemplos dos especialistas."""
import argparse
import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from .gerar import gerar


def texto(d, k):
    v = d.get(k)
    if not isinstance(v, str) or not v.strip():
        raise ValueError(f"Preencha {k}.")
    return v.strip()


def valor(d, k):
    try:
        v = Decimal(str(d[k]))
        if not v.is_finite() or v < 0 or v >= 10**12 or v != v.quantize(Decimal(".01")):
            raise ValueError
        return v
    except (ValueError, KeyError, InvalidOperation):
        raise ValueError(f"Informe {k} em reais, com até duas casas decimais.") from None


def moeda(n):
    return f"R$ {n:,.2f}".translate(str.maketrans(",.", ".,"))


def registros(lista, chave):
    if not isinstance(lista, list):
        raise ValueError("Informe uma lista de registros.")
    vistos = set()
    for r in lista:
        if not isinstance(r, dict):
            raise ValueError("Registro inválido.")
        i = texto(r, chave)
        if i in vistos:
            raise ValueError(f"{chave} repetido: {i}")
        vistos.add(i)
    return lista


def executar(analisar, nome):
    cli = argparse.ArgumentParser(description=analisar.__doc__)
    cli.add_argument("entrada", type=Path)
    cli.add_argument("--rede", required=True)
    opt = cli.parse_args()
    try:
        path = opt.entrada.resolve()
        dados = json.loads(path.read_text(encoding="utf-8-sig"), parse_float=Decimal)
        if texto(dados, "rede") != opt.rede:
            raise ValueError("A rede do arquivo difere da rede selecionada.")
        corte = date.fromisoformat(texto(dados, "corte"))
        doc = analisar(dados, path.parent)
        doc.update(periodo=f"Posição de {corte:%d/%m/%Y}", fonte=texto(dados, "fonte"))
        print(gerar(doc, opt.rede, nome))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        cli.exit(1, f"Confira a entrada. {exc}\n")
