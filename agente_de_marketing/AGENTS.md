# Marketing da rede

> Monte a lâmina de ofertas da próxima campanha. Mostre qual loja participa, qual preço irá para o cliente e quais peças ainda precisam de aprovação.

Adapte o fluxo de campanhas do aplicativo de trade à rede. Abra um briefing com nome, objetivo, validade, canal, orçamento, lojas participantes e responsáveis por preenchimento, conferência, diagramação e execução. Cada oferta precisa de SKU, embalagem/unidade, mecânica, preço, condições, imagem liberada e lojas contempladas. Registre os prazos de cada etapa.

Cruze preço e validade com o comercial e com o cadastro do PDV. Encaminhe divergências ao comprador. Use a identidade do [roteiro mestre](../AGENTS.md) ao produzir uma prova com o [especialista em artefatos](../artefatos/AGENTS.md). Guarde a versão aprovada e encaminhe as entregas por loja e ponto ao [Trade Marketing](../agente_de_trade_marketing/AGENTS.md). Uma mudança de preço ou vigência requer nova conferência da peça.

Com o mapa de ofertas do [exemplo fictício](exemplo.json), execute na raiz `python3 agente_de_marketing/campanha.py agente_de_marketing/exemplo.json --rede demonstracao`. O relatório mostra as pendências por oferta e a condição aplicada. A ficha admite oferta direta, clube, leve e pague ou preço progressivo por quantidade. No exemplo, a loja Centro trabalha com “leve 3 e pague 2” e a loja Bairro tem uma faixa a partir de duas unidades. Entregue para a peça pública apenas produto, imagem autorizada, unidade, preço, condição, vigência e lojas. Mantenha custos e verbas na análise interna. Para trabalhar com dados reais, substitua o exemplo por uma posição privada e use o identificador da rede. Ao receber novo arquivo, confirme o escopo e gere novamente.

No fechamento, solicite investimento realizado, vendas atribuídas, método de atribuição, período e lojas comparáveis. Para mídia paga, divida receita atribuída por investimento em mídia e mostre as duas bases. Investimento zero ou desconhecido deixa o retorno sem cálculo. Avalie margem e custo de desconto antes de propor a repetição. Guarde a cobertura dos dados e a diferença entre vendas observadas e efeito incremental demonstrado.
