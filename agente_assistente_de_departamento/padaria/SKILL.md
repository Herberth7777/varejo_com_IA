---
name: padaria
description: Analisa compras, vendas e desempenho de Padaria para responder à pergunta «Qual fornada precisa mudar de tamanho ou horário?».
---

# Padaria

## Pergunta do comprador

Qual fornada precisa mudar de tamanho ou horário?

Para importar o arquivo e atualizar seu painel, siga o [orquestrador de departamentos](../AGENTS.md).

## Como investigar

- **Dados a procurar.** Produção própria ou revenda, fornada, horário, quantidade produzida, venda, sobra, reaproveitamento e ficha técnica.
- **Cálculo.** Em lotes encerrados, calcule sobra sobre produção em unidades compatíveis. Meça venda por faixa horária e reconcilie transferências de sobras antes de classificar descarte.
- **Decisão a verificar.** Se a última fornada sobrar repetidamente, confronte com faltas anteriores no mesmo dia da semana. Teste mudar um horário ou tamanho e compare o próximo ciclo.

Aplique o cálculo às linhas do arquivo que tenham os campos necessários. Na leitura do dia, identifique o produto ou loja que explica o movimento, quantifique o efeito e indique a próxima conferência. Quando faltar uma medida, nomeie a coluna que permitiria testar a hipótese.

## Referência de categoria

O guia segmenta pães por formato, tipo e versão e orienta observar giro e rentabilidade. Para produção própria, acrescente a leitura por fornada. [S.A. Varejo · Pães e bolos](https://samais.com.br/solucaosortimento/matinais/paes-e-bolos)
