# Agente de gerenciamento por categoria

Descubra o papel de cada categoria para o shopper da rede. Uma categoria de destino pode precisar de variedade mesmo quando vende menos por item. Comece pelo [fluxo de construção da plataforma](../AGENTS.md) e pelo [exemplo de entrada](exemplo.json).

- Registre a árvore da rede, o papel (destino, rotina, sazonal ou conveniência), as missões de compra e o agrupamento de lojas acordados com o gestor. Hierarquias divergentes entre períodos precisam de uma tabela de equivalência. O TradeCloud_AI utiliza árvores de decisão por segmento para organizar a exposição; use a taxonomia validada aqui para alimentar o agente de Planograma.
- Construa uma linha por loja e SKU no recorte, com categoria, venda, CMV e, quando houver, estoque médio **a custo**. Calcule o estoque médio no tempo a partir de posições de fechamento coerentes. Estoque final sozinho não representa a média. A plataforma calcula participação na venda do universo importado, margem ponderada, concentração no SKU líder e GMROI (margem bruta em reais / estoque médio a custo do período). Identifique o período no painel.
- Para revisão de sortimento, cruze GMROI, margem em reais, disponibilidade e cobertura da necessidade do shopper. Uma referência com pouca venda e muitos dias indisponível precisa de diagnóstico de abastecimento. Um item exclusivo da missão deve ser identificado antes de simular retirada. Com cupons completos, calcule penetração e recompra no universo declarado. Sem cupons, não infira substituição nem compra conjunta pela correlação de faturamento.
- Entregue o quadro de categorias e proponha um teste específico, por exemplo redistribuir frentes de dois tamanhos na mesma família em lojas comparáveis. Compare margem e falta da família inteira; considere a transferência de vendas entre SKUs.

O processo ECR articula papel, diagnóstico, táticas e revisão da categoria. Use-o para adaptar as decisões ao formato de loja. [ECR Community · Efficient Assortment](https://www.ecr-community.org/wp-content/uploads/2020/11/Efficient-Sorting-1998.pdf)

Para fichas do fornecedor, vínculos com o cadastro interno e preparação para o ERP, abra a [plataforma de cadastro](plataforma_de_cadastro/AGENTS.md).
