"""Custo do lote, custo vendável e preço para margem sobre a venda."""

from decimal import Decimal, ROUND_CEILING

from medidas import codigo, linhas, numero

UNIDADES = {
    "g": ("massa", 1),
    "kg": ("massa", 1000),
    "ml": ("volume", 1),
    "l": ("volume", 1000),
    "un": ("contagem", 1),
}


def custo_ingrediente(item):
    nome = codigo(item, "ingrediente")
    compra = UNIDADES.get(codigo(item, "unidade_compra").lower())
    uso = UNIDADES.get(codigo(item, "unidade_uso").lower())
    if compra is None or uso is None or compra[0] != uso[0]:
        raise ValueError(f"{nome}: confira as unidades de compra e de uso.")
    embalagem = numero(item, "quantidade_embalagem", positivo=True) * compra[1]
    consumido = numero(item, "quantidade_usada", positivo=True) * uso[1]
    return {
        "ingrediente": nome,
        "custo": numero(item, "preco_embalagem") * consumido / embalagem,
    }


def analisar(ficha):
    resultados = []
    produtos = set()
    for receita in linhas(ficha, "receitas"):
        produto = codigo(receita, "produto")
        unidade = codigo(receita, "unidade_venda").lower()
        if unidade not in {"un", "kg", "l"} or produto in produtos:
            raise ValueError(
                f"{produto}: confira a unidade de venda e use uma ficha por produto."
            )
        produtos.add(produto)
        rendimento = numero(receita, "rendimento_vendavel", positivo=True)
        margem = numero(receita, "margem_desejada_pct")
        if margem >= 100:
            raise ValueError(
                f"{produto}: a margem sobre a venda deve ser inferior a 100%."
            )
        itens = [custo_ingrediente(item) for item in linhas(receita, "ingredientes")]
        ingredientes = sum(item["custo"] for item in itens)
        extras = (
            numero(receita, "outros_custos_lote")
            if "outros_custos_lote" in receita
            else 0
        )
        lote = ingredientes + extras
        if lote == 0:
            raise ValueError(
                f"{produto}: o custo total deve ser positivo para simular margem."
            )
        unitario = lote / rendimento
        preco = (unitario / (1 - margem / 100)).quantize(
            Decimal("0.01"), rounding=ROUND_CEILING
        )
        resultados.append(
            {
                "produto": produto,
                "unidade_venda": unidade,
                "ingredientes": itens,
                "custo_ingredientes": ingredientes,
                "outros_custos_informados": extras,
                "custo_lote": lote,
                "rendimento_vendavel": rendimento,
                "custo_por_unidade_venda": unitario,
                "margem_desejada_pct": margem,
                "preco_sugerido": preco,
                "margem_sobre_custos_informados_pct": (
                    (1 - unitario / preco) * 100
                ).quantize(Decimal("0.01")),
            }
        )
    return resultados
