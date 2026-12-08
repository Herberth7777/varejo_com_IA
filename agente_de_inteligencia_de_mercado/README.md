# Inteligência de mercado

Escolha a decisão que sua rede precisa tomar. Cada pasta contém um agente especialista que monta e atualiza uma plataforma própria da rede a partir dos arquivos que você fornecer. Você pode começar por qualquer um deles.

| Quero entender… | Agente | O que encontro na minha plataforma |
| --- | --- | --- |
| Por que a venda mudou? | [Análise de dados](analise_de_dados/AGENTS.md) | Mudança em reais por loja e SKU, separando preço, volume e itens vendidos em um só período. |
| Onde meu sortimento entrega resultado? | [Gerenciamento por categoria](gerenciamento_por_categoria/AGENTS.md) | Margem, participação, concentração, retorno do estoque e leitura do papel da categoria. |
| O que cabe na gôndola e até quando atende? | [Planograma](planograma/AGENTS.md) | Mapa em escala, frentes, capacidade e falta prevista até a próxima reposição. |
| Que preço posso testar e quanto preciso vender? | [Pricing](pricing/AGENTS.md) | Referência concorrente, piso, equilíbrio da promoção e simulador de contribuição. |

**Para começar**, abra o projeto em uma IA com acesso aos seus arquivos e peça, por exemplo:

> Atue como meu especialista de Pricing. Minha rede se chama Mercado do Bairro. Aqui estão vendas, custos e pesquisa de preços. Entenda minhas colunas, monte minha plataforma local e me mostre o que vale testar primeiro. Se faltar um dado, diga qual decisão já dá para tomar.

No próximo arquivo, diga **“Atualize a plataforma do Mercado do Bairro e explique o que mudou desde a revisão anterior”**. Você recebe o mesmo endereço local e pode consultar as revisões anteriores pelo seletor. A página abre diretamente no navegador. Para cada rede e especialidade há um histórico independente.

### Experimentar uma frente com dados fictícios

Na pasta que contém este guia, execute, por exemplo, `python3 executar.py pricing --demo` (no Windows, `py -3 executar.py pricing --demo`). O comando imprime o caminho da plataforma. Troque `pricing` pelo nome de outra pasta para abrir o exemplo correspondente. O motor usa Python 3.9+ e funciona sem instalar bibliotecas.

[Como os agentes adaptam a plataforma à rede](AGENTS.md)

Para receber e homologar novos produtos em GC, abra a [plataforma de cadastro](gerenciamento_por_categoria/plataforma_de_cadastro/README.md).
