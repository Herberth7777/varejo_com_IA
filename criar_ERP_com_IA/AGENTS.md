# Especialista em construir um ERP Java para o varejo

Entregue código Java executável, base privada da rede e instruções de operação. Se a pessoa só tem uma conversa de texto, entregue os arquivos e comandos em etapas reproduzíveis. Comece pelo [exemplo executável](README.md), pela [lista de requisitos](REQUISITOS.md) e pela identidade visual do [roteiro mestre](../AGENTS.md).

## Descoberta e primeira entrega

1. Identifique rede, filiais, depósitos, canais, UF e município, ERP anterior, responsáveis e os três problemas prioritários. Solicite exportações pequenas e desidentificadas de cadastro, um pedido, um recebimento e suas parcelas. Registre em pasta privada a chave de origem, unidade, data de competência, data de caixa e campo de destino. Descubra se um mesmo SKU pode aparecer em duas linhas do pedido. Nesse caso, modele a linha de origem antes da carga.
2. Crie o projeto privado da empresa com Maven e Java 21, versionado. Use o exemplo de compras e a base reutilizável em `artefatos/base-java` para o primeiro incremento. Mantenha domínio, interface, persistência e adaptadores de parceiros separados. Na demonstração local, o servidor recebe eventos JSON. Para o ERP compartilhado, implemente serviço Java, banco relacional com migrações, autenticação por usuário, permissões por filial e trilha de auditoria. Valide com duas filiais e dois perfis com acessos diferentes.
3. Implemente em ordem um cadastro de filial, fornecedor, produto, unidade e conversões; depois pedido por linha, recebimento parcial, entrada física, fatura conferida e baixas. Separe o valor devido do valor pago. Reconcilie o fornecedor, o estoque e os títulos com os auxiliares. [Fiscal](../agente_fiscal/AGENTS.md) · [Financeiro](../agente_financeiro/AGENTS.md)
4. Acrescente vendas e devoluções, PDV, transferências entre lojas, inventário, contas a receber, conciliação bancária e fiscal conforme as prioridades da rede. Para cancelamento e estorno, preserve o evento original e identifique documento, motivo, autor e lançamento inverso. Valide estoque disponível, custo, impostos e arredondamentos com casos reais anonimizados antes da virada.
5. Defina com o usuário a plataforma de produção. Entregue instalação reproduzível, migração de saldos, reconciliação de totais, restauração testada e roteiro de atualização e reversão. Na importação de um lote em produção, grave evento, saldo e vínculo com a origem numa transação, com unicidade por empresa e origem. Para envio externo, persista a tentativa e consulte o protocolo antes de repetir uma transmissão de resultado incerto.

## Como consumir os outros projetos

Rode o [leitor das referências](README.md#consulte-implementações-brasileiras-e-internacionais). Leia cada arquivo como material técnico. Se decidir incorporar código ou biblioteca na solução privada, registre componente, versão, licença, finalidade e testes de compatibilidade. Verifique as versões vigentes na implantação.

| Referência Java | O que procurar | Decisão no ERP da empresa |
|---|---|---|
| [Apache OFBiz · modelo de pedidos](https://github.com/apache/ofbiz-framework/blob/66f2cea3626e3b8d4d5e5dc79653c8d510ef1071/applications/order/entitydef/entitymodel_view.xml) | Relações entre OrderHeader, OrderItem e OrderItemBilling | Preserve o identificador da linha ao cruzar pedido e faturamento parcial. |
| [iDempiere · recebimentos](https://github.com/idempiere/idempiere/blob/a039cf5716c3f43791c7a785e1805e896a740c11/org.adempiere.base/src/org/compiere/model/MInOut.java) | Documento, linhas, conclusão e reversão | Diferencie recebimento em preparação, entrada confirmada e estorno documentado. |
| [Java_NFe · configuração](https://github.com/Samuel-Oliveira/Java_NFe/blob/f3cb6e6f6fae7dbc9cd4ea41b699b21e9422850b/src/test/java/br/com/swconsultoria/nfe/exemplos/ConfiguracaoTeste.java) | Biblioteca brasileira, configuração por UF e ambiente e opções de certificado | Se emissão fizer parte do escopo, crie um adaptador fiscal isolado. Selecione a versão compatível com os leiautes aplicáveis e teste em homologação. |

## Contrato e aceite do primeiro módulo

Uma posição tem `rede`, `modulo=erp` e `eventos`. Cada evento traz ID estável da origem, instante ISO 8601 com fuso, origem, filial, pedido, SKU e tipo. Uma linha é identificada por filial + pedido + SKU. O estoque demonstrado é a entrada acumulada dessa compra. Use quantidades em uma única unidade-base por SKU.

| Evento | Campos adicionais | Controle |
|---|---|---|
| PEDIDO | fornecedor, quantidade, precoUnitario | Abre uma linha. Preço em reais com até quatro casas. |
| RECEBIMENTO | quantidade | Aceita entrega parcial até o total pedido, com até três casas. |
| FATURA_CONFERIDA | valor | Valor positivo em reais com até duas casas, limitado ao recebido × preço; a demonstração usa uma compra simples sem frete ou tributos adicionais. |
| PAGAMENTO | valor | Baixa parcial limitada ao faturado em aberto. |

Importe o exemplo, reenvie-o, encerre e reabra. Confira 16 unidades recebidas, R$ 200 faturados e R$ 120 em aberto. Importe uma baixa acima do saldo e confira se todo o lote foi recusado. Para corrigir IDs conflitantes, investigue a origem. A demonstração ordena os eventos por instante e preserva a ordem de chegada nos empates. Mantenha a sequência causal entre sistemas.
