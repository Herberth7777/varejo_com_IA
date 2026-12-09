"""Conciliação física do hortifrúti por loja, produto e lote em um período."""

from medidas import codigo, linhas, numero


def analisar(ficha):
    saida = []
    chaves = set()
    for lote in linhas(ficha, "lotes"):
        loja, sku, identificador = (codigo(lote, k) for k in ("loja", "sku", "lote"))
        chave = (loja, sku, identificador)
        if chave in chaves:
            raise ValueError(f"Lote repetido no período: {chave}.")
        chaves.add(chave)
        unidade = codigo(lote, "unidade")
        disponivel = sum(
            numero(lote, k) for k in ("inicial", "recebida", "transferencia_entrada")
        )
        descarte = numero(lote, "descarte")
        saidas = sum(
            numero(lote, k)
            for k in ("vendida", "devolvida", "transferencia_saida", "descarte")
        )
        diferenca = disponivel - saidas - numero(lote, "final_vendavel")
        custo = numero(lote, "custo_por_unidade")
        saida.append(
            {
                "loja": loja,
                "sku": sku,
                "lote": identificador,
                "unidade": unidade,
                "motivo_registrado": lote.get("motivo") or "Sem classificação",
                "disponivel": disponivel,
                "descarte": descarte,
                "perda_registrada_a_custo": descarte * custo,
                "descarte_pct_disponivel": 100 * descarte / disponivel
                if disponivel and not diferenca
                else None,
                "diferenca_a_conferir": diferenca,
                "situacao": "Conferir pesagens e movimentos"
                if diferenca
                else "Conciliado",
            }
        )
    return sorted(saida, key=lambda r: r["perda_registrada_a_custo"], reverse=True)
