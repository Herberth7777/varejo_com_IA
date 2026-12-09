---
name: acougue
description: Analisa compras, vendas e desempenho de Açougue para responder à pergunta «Quais cortes geram margem suficiente para sustentar a compra da peça?».
---

# Açougue

## Pergunta do comprador

Quais cortes geram margem suficiente para sustentar a compra da peça?

Para importar o arquivo e atualizar seu painel, siga o [orquestrador de departamentos](../AGENTS.md).

## Analista comercial de Açougue

Aplique o [roteiro do analista comercial](../analista_comercial.md) aos grupos e unidades desta categoria. Entregue margem, perdas, ruptura observada e comparação de mercado com fonte e período. Identifique o dado ausente quando um indicador depender de nova informação. Para vínculo da peça e do corte com o SKU autorizado para venda, acione o [especialista em segmentação de cortes](cortes.md) e incorpore seus resultados ao parecer.

## Como investigar

- **Dados a procurar.** Espécie, peça de origem, corte, kg recebidos, kg aproveitáveis, custo do lote e destino das aparas.
- **Cálculo.** Calcule o rendimento por lote como kg aproveitáveis divididos pelos kg recebidos. Concilie cortes, aparas aproveitadas e descarte sem contar a mesma saída duas vezes.
- **Decisão a verificar.** Se o faturamento subir e a margem cair, decomponha por corte e compare custo por kg aproveitável entre lotes equivalentes. Antes de renegociar, confira a pesagem com a desossa.

Aplique o cálculo às linhas do arquivo que tenham os campos necessários. Na leitura do dia, identifique o produto ou loja que explica o movimento, quantifique o efeito e indique a próxima conferência. Quando faltar uma medida, nomeie a coluna que permitiria testar a hipótese.

## Referência de categoria

A reportagem relaciona a escolha dos cortes às ocasiões de consumo e ao acompanhamento de volume, vendas e lucro. [S.A. Varejo · Saiba como potencializar a seção de açougue](https://samais.com.br/detalhe/reportagens/saiba-como-potencializar-a-secao-de-acougue)
