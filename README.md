# Varejo com IA

[![Horizon Insights apresenta Varejo com IA. Da abertura da loja ao fechamento do caixa.](docs/imagens/capa.webp)](https://www.horizonsinsights.com/)

Escolha uma tarefa que você faz na loja, abra o especialista e experimente o pedido com **qualquer IA**. Cada pasta traz instruções em português. As demonstrações usam dados fictícios.

[![Entrar no hub da comunidade](docs/imagens/botao-hub.svg)](https://varejocomia.herberth.dev/)

No hub, busque experiências por tarefa, baixe os exemplos e conte como aplicou IA na sua loja.

**[Abrir o guia visual](https://herberth7777.github.io/varejo_com_IA/)** · [Conhecer a Horizon Insights](https://www.horizonsinsights.com/) · [Baixar o projeto](https://github.com/Herberth7777/varejo_com_IA/archive/refs/heads/main.zip)

## Comece com um pedido

1. Abra o [primeiro assistente](criando_seu_primeiro_agente_de_ia/README.md). O exercício leva você da agenda ao rascunho de um e-mail.
2. Se a IA usa arquivos, abra o projeto e peça que leia o [roteiro mestre](AGENTS.md). Em uma conversa de texto, cole o roteiro do especialista e o exemplo que deseja usar. As funções de abrir arquivos, gerar painéis e enviar mensagens dependem dos recursos da ferramenta.
3. Copie este pedido para experimentar agora:

> Na quinta, posso atender entre 9h e 11h. Tenho reunião das 9h às 9h30 e treinamento das 10h às 11h. Encontre meia hora livre e prepare uma resposta curta para a Bia. Quero revisar o e-mail antes de enviar.

**Prefere começar por um painel?** [Explore vendas e perdas do FLV](https://herberth7777.github.io/varejo_com_IA/demos/flv.html) ou [selecione um dia no caixa projetado](https://herberth7777.github.io/varejo_com_IA/demos/caixa.html). Ambos abrem no navegador.

## Escolha sua área

### Rotina de loja

| Prévia | Especialista e pedido para experimentar |
| --- | --- |
| <a href="criando_seu_primeiro_agente_de_ia/README.md"><img src="docs/imagens/agenda.webp" width="164" alt="Agenda de quinta com uma janela entre a reunião e o treinamento."></a> | **[Assistente pessoal](criando_seu_primeiro_agente_de_ia/README.md)**<br>“Encontre meia hora livre na agenda de quinta e prepare um e-mail para a Bia. Quero revisar antes de enviar.” |
| <a href="artefatos/AGENTS.md"><img src="docs/imagens/artefatos.webp" width="164" alt="Checklist de abertura da loja com uma ação de Compras."></a> | **[Criação de artefatos](artefatos/AGENTS.md)**<br>“Transforme as pendências da abertura em um checklist com responsável, prazo e forma de conferir.” |

### Operação comercial

| Prévia | Especialista e pedido para experimentar |
| --- | --- |
| <a href="agente_assistente_de_departamento/AGENTS.md"><img src="docs/imagens/compras.webp" width="164" alt="Painel de indicadores de compras da demonstração de FLV."></a> | **[Compras por departamento](agente_assistente_de_departamento/AGENTS.md)**<br>“Sou comprador de FLV. Compare venda e perda de banana e tomate e mostre o que conferir na próxima entrega.” |
| <a href="agente_de_inteligencia_de_mercado/AGENTS.md"><img src="docs/imagens/mercado.webp" width="164" alt="Esquema de exposição de café na gôndola."></a> | **[Inteligência de mercado](agente_de_inteligencia_de_mercado/AGENTS.md)**<br>“Com o exemplo de café, desenhe a gôndola e mostre qual SKU pode faltar antes da reposição.” |
| <a href="agente_de_marketing/AGENTS.md"><img src="docs/imagens/marketing.webp" width="164" alt="Prova de oferta de café em pacote de 500 g."></a> | **[Marketing](agente_de_marketing/AGENTS.md)**<br>“Monte a lâmina de café por loja. Qual oferta já pode ir para a arte e qual preço ainda precisa de conferência?” |
| <a href="agente_de_trade_marketing/AGENTS.md"><img src="docs/imagens/trade.webp" width="164" alt="Registro de comprovação de duas pontas de gôndola."></a> | **[Trade Marketing](agente_de_trade_marketing/AGENTS.md)**<br>“Confira os pontos negociados. Quais lojas já têm foto aceita e onde o prazo venceu?” |

### Gestão da rede

| Prévia | Especialista e pedido para experimentar |
| --- | --- |
| <a href="agente_de_controladoria/AGENTS.md"><img src="docs/imagens/caixa.webp" width="164" alt="Curva de caixa de 28 dias da demonstração da rede."></a> | **[Controladoria](agente_de_controladoria/AGENTS.md)**<br>“Projete o caixa das próximas quatro semanas. Em que dia o saldo fica negativo e quais pagamentos explicam a queda?” |
| <a href="agente_financeiro/AGENTS.md"><img src="docs/imagens/financeiro.webp" width="164" alt="Conferência entre o razão de fornecedores e as duas parcelas."></a> | **[Financeiro e contabilidade](agente_financeiro/AGENTS.md)**<br>“Compare o crédito de R$ 1.000 no razão com as parcelas de R$ 600 e R$ 350. Quanto falta conciliar?” |
| <a href="agente_fiscal/AGENTS.md"><img src="docs/imagens/fiscal.webp" width="164" alt="Ficha de conferência de uma NF-e com evidência pendente."></a> | **[Fiscal](agente_fiscal/AGENTS.md)**<br>“Confira a nota fictícia com o ERP. Mostre quais evidências faltam antes de encaminhar a compra ao Financeiro.” |
| <a href="agente_juridico/AGENTS.md"><img src="docs/imagens/juridico.webp" width="164" alt="Consulta a textos sobre jornada, repouso e comércio."></a> | **[Jurídico](agente_juridico/AGENTS.md)**<br>“Minha loja quer abrir no feriado. Que informações de município, categoria e convenção você precisa para analisar o caso?” |
| <a href="criar_ERP_com_IA/AGENTS.md"><img src="docs/imagens/erp.webp" width="164" alt="Pedido de 20 unidades, 16 recebidas e saldo a pagar de R$ 120."></a> | **[ERP em Java](criar_ERP_com_IA/AGENTS.md)**<br>“Crie meu ERP em Java. Cruze pedido, recebimento parcial, fatura e pagamento e mostre o que falta receber e pagar.” · [Executar a demonstração](criar_ERP_com_IA/README.md) |
| <a href="plataforma_para_centro_de_distribuicao/AGENTS.md"><img src="docs/imagens/cd.webp" width="164" alt="Demanda de 20 caixas, 14 expedidas e 12 confirmadas pela loja."></a> | **[Centro de distribuição em Java](plataforma_para_centro_de_distribuicao/AGENTS.md)**<br>“Monte meu painel do CD em Java. Por loja e SKU, mostre o que falta receber, separar, expedir e confirmar.” · [Executar a demonstração](plataforma_para_centro_de_distribuicao/README.md) |

### Especialistas de inteligência de mercado

| Especialista | Exemplo de pedido |
| --- | --- |
| [Análise de dados](agente_de_inteligencia_de_mercado/analise_de_dados/AGENTS.md) | Quanto da variação de vendas veio de preço e quanto veio de volume? |
| [Gerenciamento por categoria](agente_de_inteligencia_de_mercado/gerenciamento_por_categoria/AGENTS.md) | Quais produtos concentram margem e quais consomem mais estoque? |
| [Planograma](agente_de_inteligencia_de_mercado/planograma/AGENTS.md) | Quantas frentes de café cabem na prateleira de 600 mm? |
| [Pricing](agente_de_inteligencia_de_mercado/pricing/AGENTS.md) | Com esse custo e o preço do concorrente, quanto preciso vender para a promoção se pagar? |
| [Cadastro de produtos](agente_de_inteligencia_de_mercado/gerenciamento_por_categoria/plataforma_de_cadastro/AGENTS.md) | Leia a ficha do fornecedor e sinalize os campos que preciso vincular ao meu ERP. |

<details>
<summary><strong>Ver os 16 departamentos e uma pergunta para cada comprador</strong></summary>

Cada pasta inclui um [analista comercial de compras](agente_assistente_de_departamento/analista_comercial.md). Para tarefas de produção e perecíveis, abra [perdas do hortifrúti](agente_assistente_de_departamento/flv/perdas.md), [segmentação de cortes](agente_assistente_de_departamento/acougue/cortes.md) ou [custo e margem das receitas](agente_assistente_de_departamento/padaria/receitas.md).

| Departamento | Exemplo de pedido |
| --- | --- |
| [Açougue](agente_assistente_de_departamento/acougue/SKILL.md) | Quais cortes geram margem suficiente para sustentar a compra da peça? |
| [Bazar](agente_assistente_de_departamento/bazar/SKILL.md) | Quais utilidades ocupam espaço sem remunerar o estoque? |
| [Bebidas](agente_assistente_de_departamento/bebidas/SKILL.md) | O crescimento veio de mais litros vendidos ou da troca de embalagens? |
| [Congelados](agente_assistente_de_departamento/congelados/SKILL.md) | Que famílias justificam o espaço disponível nos freezers? |
| [Empório](agente_assistente_de_departamento/emporio/SKILL.md) | Quais itens de diferenciação sustentam margem sem imobilizar a compra? |
| [FLV](agente_assistente_de_departamento/flv/SKILL.md) | Onde reduzir quebra sem deixar a banca vazia? |
| [Frios](agente_assistente_de_departamento/frios/SKILL.md) | O fracionamento melhora a margem depois das sobras de balcão? |
| [Limpeza](agente_assistente_de_departamento/limpeza/SKILL.md) | O cliente está comprando mais produto ou migrando para concentrados? |
| [Mercearia doce](agente_assistente_de_departamento/mercearia-doce/SKILL.md) | A promoção ampliou a venda da família ou deslocou vendas de outro formato? |
| [Mercearia salgada](agente_assistente_de_departamento/mercearia-salgada/SKILL.md) | A margem mudou por preço, tamanho do pacote ou volume dos básicos? |
| [Padaria](agente_assistente_de_departamento/padaria/SKILL.md) | Qual fornada precisa mudar de tamanho ou horário? |
| [Peixes](agente_assistente_de_departamento/peixes/SKILL.md) | Quanto custa o quilo vendável de cada espécie e apresentação? |
| [Perfumaria](agente_assistente_de_departamento/perfumaria/SKILL.md) | Qual benefício ou linha explica a mudança nas vendas de cuidados pessoais? |
| [Pet shop](agente_assistente_de_departamento/pet-shop/SKILL.md) | Há disponibilidade das rações recorrentes e espaço rentável para sachês e petiscos? |
| [Rotisseria](agente_assistente_de_departamento/rotisseria/SKILL.md) | Qual prato e turno precisam de ajuste na próxima produção? |
| [Saudáveis](agente_assistente_de_departamento/saudaveis/SKILL.md) | Quais necessidades de compra têm variedade suficiente e boa disponibilidade? |

</details>

## Leve para a sua loja

Abra o [roteiro mestre](AGENTS.md) e informe o nome da rede. Ao criar uma plataforma, o assistente pode usar a logo e a cor da sua empresa. Guarde os dados reais da operação na pasta local indicada pelo especialista. No próximo dia, envie a nova posição e peça que atualize o painel.
