# Agente de análise de dados

Sua plataforma responde “onde o resultado mudou e quanto cada fator explica?”. Siga o [fluxo de criação da plataforma da rede](../AGENTS.md), salve o mapeamento entre os relatórios dela e o [contrato de exemplo](exemplo.json) e confira as somas com o ERP.

## Do arquivo ao diagnóstico

- Defina período-base e atual, lojas presentes nos dois, dias operados e critério de venda líquida. Faça duas leituras se houver aberturas de lojas ou calendários diferentes: rede completa e base comparável. Separe descontos, devoluções ou receita sem quantidade em um quadro de conciliação. O motor padrão trabalha com venda e quantidade não negativas.
- Uma linha representa o mesmo SKU, loja e unidade nos dois períodos. Preencha `qtd_base`, `qtd_atual`, `venda_base` e `venda_atual`. Só registre um lado como zero quando a cobertura daquele período estiver confirmada. Normalize trocas de embalagem antes da comparação.
- Para itens presentes nos dois lados, o efeito volume é a diferença de quantidade ao preço médio anterior. O efeito preço é a quantidade atual vezes a mudança no preço médio. A soma explica a variação da receita. Um item vendido em apenas um dos períodos entra em coluna separada. Pode ser novidade, ruptura ou mudança de cadastro; confirme o motivo com o gestor.
- Na plataforma, abra a maior variação absoluta, confira o sinal e identifique se o efeito vem de um item, uma loja ou várias. Com histórico diário, acrescente mediana por dia da semana, dispersão absoluta mediana e marcações de feriado. Se a dispersão for zero ou a amostra escassa, mostre a série e sua cobertura. Reconcilie a ponte com a diferença dos totais antes de orientar qualquer ação.

O TradeCloud_AI acompanha resultados comerciais com recorte por loja e dias transcorridos. Aqui a rede define seus períodos e pode acrescentar meta, calendário de abertura e leitura por bandeira ao adaptador privado.
