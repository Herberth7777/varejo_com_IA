# Assistente de departamento

Entregue o relatório do dia à sua IA e peça uma decisão que ajude na próxima compra. O comprador de FLV pode perguntar qual item merece conferência no recebimento. O de Bebidas pode perguntar se a venda cresceu porque saíram mais litros ou porque mudou o tamanho das embalagens.

[Abrir um painel de exemplo com dados fictícios](exemplos/painel-ficticio.html) · [Ver os dados do primeiro arquivo](exemplos/abertura-ficticia.csv) · [Ver a atualização](exemplos/atualizacao-ficticia.csv)

## Na primeira vez

Abra o projeto em uma IA com acesso a arquivos locais, anexe a exportação do seu sistema e copie o pedido abaixo. Substitua o nome do departamento pelo seu.

> Sou comprador de FLV. Leia o AGENTS.md do assistente de departamento e a skill de FLV. Importe meu arquivo, confira o total com a origem e abra meu painel. O que preciso verificar hoje, quanto representa e por quê?

A IA organiza o histórico na sua máquina. Abra o arquivo `local/painel.html` dentro da pasta do seu departamento em um navegador atual. Ele funciona sem servidor e sem conexão de rede. O painel abre no último mês presente na base, permite filtrar loja, família e datas, comparar períodos e consultar os produtos. O tratamento de arquivos pela ferramenta de IA segue as configurações dessa ferramenta.

## No dia seguinte

> Segue o novo arquivo do mesmo departamento. Atualize o histórico e o parecer, mostre o que mudou e me entregue o mesmo painel.

Abra novamente o HTML ou atualize a página se ela já estiver aberta. Para criar outra área, basta pedir **“Meu departamento é Flores. Aqui estão o nome e a base. Crie meu especialista e meu primeiro painel.”**

## O que o analista de compras entrega

Cada departamento acompanha margem, perdas, ruptura e mercado com o [roteiro comercial](analista_comercial.md). Três tarefas têm especialistas próprios. Abra um exemplo e experimente com a IA de sua preferência.

| Tarefa | Pedido para experimentar |
| --- | --- |
| [Perdas no FLV](flv/perdas.md) | Quanto do tomate foi descartado, quanto voltou ao fornecedor e o saldo do lote fecha? |
| [Segmentação dos cortes](acougue/cortes.md) | Confira cada corte com a peça de origem e o SKU autorizado. O que pode seguir para venda e o que precisa de conferência? |
| [Receitas da padaria](padaria/receitas.md) | Minha receita rende 12 pães. Quanto custa cada um e qual preço atende à minha margem de 30%? |

## Especialistas

| Departamento | Pergunta de compra |
| --- | --- |
| [Açougue](acougue/SKILL.md) | Quais cortes geram margem suficiente para sustentar a compra da peça? |
| [Bazar](bazar/SKILL.md) | Quais utilidades ocupam espaço sem remunerar o estoque? |
| [Bebidas](bebidas/SKILL.md) | O crescimento veio de mais litros vendidos ou da troca de embalagens? |
| [Congelados](congelados/SKILL.md) | Que famílias justificam o espaço disponível nos freezers? |
| [Empório](emporio/SKILL.md) | Quais itens de diferenciação sustentam margem sem imobilizar a compra? |
| [FLV](flv/SKILL.md) | Onde reduzir quebra sem deixar a banca vazia? |
| [Frios](frios/SKILL.md) | O fracionamento melhora a margem depois das sobras de balcão? |
| [Limpeza](limpeza/SKILL.md) | O cliente está comprando mais produto ou migrando para concentrados? |
| [Mercearia doce](mercearia-doce/SKILL.md) | A promoção ampliou a venda da família ou deslocou vendas de outro formato? |
| [Mercearia salgada](mercearia-salgada/SKILL.md) | A margem mudou por preço, tamanho do pacote ou volume dos básicos? |
| [Padaria](padaria/SKILL.md) | Qual fornada precisa mudar de tamanho ou horário? |
| [Peixes](peixes/SKILL.md) | Quanto custa o quilo vendável de cada espécie e apresentação? |
| [Perfumaria](perfumaria/SKILL.md) | Qual benefício ou linha explica a mudança nas vendas de cuidados pessoais? |
| [Pet shop](pet-shop/SKILL.md) | Há disponibilidade das rações recorrentes e espaço rentável para sachês e petiscos? |
| [Rotisseria](rotisseria/SKILL.md) | Qual prato e turno precisam de ajuste na próxima produção? |
| [Saudáveis](saudaveis/SKILL.md) | Quais necessidades de compra têm variedade suficiente e boa disponibilidade? |

[Instruções para a IA, formatos de arquivo e regras de cálculo](AGENTS.md)
