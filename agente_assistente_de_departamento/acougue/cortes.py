"""Conferência das saídas de desossa com o catálogo validado pela rede."""

from medidas import codigo, linhas, numero


def chave_corte(registro):
    return tuple(codigo(registro, k) for k in ("especie", "peca", "corte", "sku"))


def analisar(ficha, catalogo):
    catalogados = set()
    ativos = set()
    for item in linhas(catalogo, "cortes"):
        chave = chave_corte(item)
        if chave in catalogados or not isinstance(item.get("ativo"), bool):
            raise ValueError(
                "Corrija a autorização duplicada ou o estado de um corte no catálogo."
            )
        catalogados.add(chave)
        if item["ativo"]:
            ativos.add(chave)
    lotes = set()
    resultados = []
    for lote in linhas(ficha, "lotes"):
        loja, identificador = (codigo(lote, k) for k in ("loja", "lote"))
        if (loja, identificador) in lotes:
            raise ValueError("Lote repetido na mesma loja.")
        lotes.add((loja, identificador))
        entrada = numero(lote, "entrada_kg", positivo=True)
        saldo = (
            entrada
            - numero(lote, "aparas_kg")
            - numero(lote, "descarte_kg")
            - numero(lote, "remanescente_kg")
        )
        liberados, pendentes = [], []
        segmentos = []
        for item in linhas(lote, "saidas"):
            peso = numero(item, "kg", positivo=True)
            saldo -= peso
            corte, sku = codigo(item, "corte"), codigo(item, "sku")
            chave = (codigo(lote, "especie"), codigo(lote, "peca"), corte, sku)
            motivos = []
            if chave not in ativos:
                motivos.append("Vínculo ausente ou inativo no catálogo da rede")
            if item.get("conferido_fisicamente") is not True:
                motivos.append("Identificação física pendente")
            segmentos.append(({"corte": corte, "sku": sku, "kg": peso}, motivos))
        for segmento, motivos in segmentos:
            if saldo:
                motivos.append("Peso do lote sem conciliação")
            if motivos:
                pendentes.append(dict(segmento, motivos=motivos))
            else:
                liberados.append(segmento)
        resultados.append(
            {
                "loja": loja,
                "lote": identificador,
                "diferenca_kg": saldo,
                "aptos_para_venda": liberados,
                "pendencias": pendentes,
            }
        )
    return resultados
