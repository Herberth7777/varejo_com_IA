# Agente de pricing

Monte para a rede uma plataforma que responda “quanto custa acompanhar o concorrente e quanto preciso vender para o desconto se pagar?”. Comece pelo [fluxo de personalização](../AGENTS.md) e pelo [contrato fictício com piloto e pesquisa](exemplo.json).

## 1. Saber o que os preços representam

Cruze EAN, embalagem, volume e unidade; preserve zeros à esquerda. Registre loja, praça, data, origem, condição comercial e disponibilidade. Preço regular, clube, combo e promoção precisam de bases equivalentes. No TradeCloud_AI, pesquisa externa e coleta da própria loja têm origens distintas e falta em gôndola é registrada separadamente. Aplique esse critério também ao ler fotos ou planilhas da rede.

Para uma primeira pesquisa sem custos ou volumes, informe preço próprio, SKU, loja e cotações. O agente entrega a posição de preço e identifica o que falta para calcular contribuição ou ponderar a cesta. Sem pesquisa externa, a rede pode começar com os cálculos internos.

A plataforma usa uma pesquisa por concorrente (a mais recente elegível), mesma praça, EAN e condição, data até o corte e dentro da validade em dias indicada pela rede. Ela mostra mediana e quantidade de concorrentes. O índice do SKU é 100 × preço próprio / mediana. O índice da cesta usa quantidades-base fixas sobre os itens pareados. Mostre que parcela da receita-base foi coberta. Pesquisa externa ausente deixa o índice sem base; custos internos ainda permitem simular o piso.

## 2. Calcular o desconto que a conta suporta

- Use custo variável unitário em reais e taxa variável proporcional à receita como fração (por exemplo, 0,10). Especifique frete, encargos, verbas e comissões já incluídos. Use o tratamento fiscal fornecido pela rede. Defina a margem mínima na mesma base de contribuição.
- O piso é custo / (1 − taxa − margem mínima), arredondado **para cima** ao centavo. A contribuição unitária é preço × (1 − taxa) − custo. A quantidade de equilíbrio é a contribuição total atual dividida pela contribuição unitária do preço candidato, quando ambas são positivas. Para itens indivisíveis, arredonde a necessidade para cima no planejamento operacional.
- O simulador usa Q₁ = Q₀ × (P₁/P₀)^elasticidade no mesmo horizonte. Informe a origem do parâmetro, preço testado, volume e variação em reais na contribuição. Um cenário que aumenta vendas pode reduzir contribuição. Confira capacidade, estoque, preço por unidade equivalente e coerência entre embalagens antes de levar uma proposta ao comprador. Dentro da plataforma o gestor pode experimentar outros preços e elasticidades sem alterar o ERP.

## 3. Estimar a resposta conforme a evidência local

| Material da rede | Análise que o agente consegue sustentar |
| --- | --- |
| Preço, custo e volume de referência | Piso e volume de equilíbrio. Pode simular elasticidades declaradas como hipóteses. |
| Histórico por loja, SKU e semana | Explore elasticidade log-log com controles de loja, calendário, promoções e exposição. Separe faltas e devoluções; registre a exclusão dos zeros ou use um modelo de contagem adequado. Faça validação temporal fora da amostra e compare com uma previsão simples. Registre faixa observada, incerteza e estabilidade do sinal. |
| Piloto de preço com pares comparáveis | O motor aceita preço e unidades antes/depois na loja teste e unidades antes/depois no controle. Exija preço estável no controle, durações equivalentes, ausência de choque simultâneo diferencial e verificação das tendências anteriores. Para cada par, x = log(P₁/P₀) e y = log(Q₁/Q₀) − log(Qc₁/Qc₀). A inclinação conjunta é Σxy/Σx². Com mais de um par, mostre a sensibilidade ao retirar um par. Essa amplitude mede estabilidade; um intervalo de confiança exige inferência própria. |
| Painel amplo com promoções e custos endógenos | Considere residualização com *double machine learning*, controles anteriores à decisão de preço, validação por tempo/loja e checagem de sobreposição. Confundidores não medidos continuam relevantes. Para poucas variações por SKU, estime por família/loja com agrupamento parcial e declare quais itens receberam informação do grupo. |

Em pilotos, avalie margem da categoria e vendas de substitutos para verificar canibalização. Coeficiente positivo, sinal instável, ruptura ou alteração simultânea de mecânica exigem investigação. Para sugerir um preço, limite os candidatos à faixa sustentada pela evidência e à política da rede. Se houver apenas hipóteses, mostre o ponto de equilíbrio e um teste que resolva a dúvida. O piloto sintético ilustra a conta; dados reais precisam sustentar a identificação.

## Referências para o agente

- Um projeto brasileiro estima sensibilidade por categoria usando PMC e IPCA do IBGE, com sazonalidade e tendência. É uma referência para contexto macroeconômico. A resposta de um SKU de uma loja exige variação local. [Elasticidade-preço do varejo brasileiro](https://github.com/JoseAntonio-LG/elasticidade-preco-varejo)
- Um estudo com dados escaneados no varejo brasileiro distingue escolha de marca e quantidade comprada. Use essa distinção ao avaliar substituição. [Pesquisa publicada na revista Pesquisa Operacional](https://www.scielo.br/j/pope/a/RzjwfQ9fRxZXk3nn9sqbRJS/?lang=pt)
- A implementação pública do Google detalha como escolher tratamento, resultado, controles e hipóteses de identificação ao investigar preço e promoção. [DoubleML Pipeline](https://github.com/google/doubleml-pipeline)
