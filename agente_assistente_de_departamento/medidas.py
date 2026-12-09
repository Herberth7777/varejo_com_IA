"""Leitura das medidas e dos códigos usados nas fichas de compras."""

from decimal import Decimal, InvalidOperation


def numero(ficha, campo, *, positivo=False):
    try:
        valor = Decimal(str(ficha[campo]).replace(",", "."))
    except (KeyError, InvalidOperation):
        raise ValueError(f"Informe um número para {campo}.") from None
    if not valor.is_finite() or valor < 0 or (positivo and valor == 0):
        raise ValueError(f"Confira o valor de {campo}.")
    return valor


def codigo(ficha, campo):
    valor = ficha.get(campo)
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"Informe {campo} em texto.")
    return valor.strip()


def linhas(ficha, campo):
    registros = ficha.get(campo)
    if (
        not isinstance(registros, list)
        or not registros
        or not all(isinstance(r, dict) for r in registros)
    ):
        raise ValueError(f"Informe uma lista de registros em {campo}.")
    return registros
