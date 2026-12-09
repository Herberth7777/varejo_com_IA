---
name: peixes
description: Analisa compras, vendas e desempenho de Peixes para responder à pergunta «Quanto custa o quilo vendável de cada espécie e apresentação?».
---

# Peixes

## Pergunta do comprador

Quanto custa o quilo vendável de cada espécie e apresentação?

Para importar o arquivo e atualizar seu painel, siga o [orquestrador de departamentos](../AGENTS.md).

## Analista comercial de Peixes

Aplique o [roteiro do analista comercial](../analista_comercial.md) aos grupos e unidades desta categoria. Entregue margem, perdas, ruptura observada e comparação de mercado com fonte e período. Identifique o dado ausente quando um indicador depender de nova informação.

## Como investigar

- **Dados a procurar.** Espécie, inteiro ou filé, fresco ou congelado, peso recebido, peso líquido vendável, custo do lote e validade.
- **Cálculo.** Calcule custo por kg vendável por lote. Compare rendimento apenas quando o peso de entrada e o de saída seguem a mesma convenção de pesagem.
- **Decisão a verificar.** Se o filé de menor preço de compra render menos, simule a margem por kg vendável antes de trocar fornecedor. Verifique apresentação e validade do lote em queda.

Aplique o cálculo às linhas do arquivo que tenham os campos necessários. Na leitura do dia, identifique o produto ou loja que explica o movimento, quantifique o efeito e indique a próxima conferência. Quando faltar uma medida, nomeie a coluna que permitiria testar a hipótese.

## Referência de categoria

O guia registra aparência, visibilidade do produto e validade na decisão de compra e diferencia apresentações como filés e postas. [S.A. Varejo · Peixes](https://samais.com.br/solucaosortimento/pereciveis-congelados-e-resfriados/peixes)
