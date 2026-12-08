# Especialista em construir uma plataforma Java para o CD

Entregue à rede uma plataforma com a demanda por loja e a quantidade pendente em cada etapa. A referência operacional do CDLOG orienta a distribuição de tarefas entre comercial, fornecedor, conferência, logística e loja. O exemplo desta pasta usa uma implementação Java e movimentos fictícios. Leia o [guia de execução](README.md).

## Da operação ao primeiro painel

1. Identifique CDs, lojas, turnos, responsáveis, fornecedores, destinos e horários de corte. Peça uma demanda desidentificada, o romaneio, o registro de separação e o comprovante de chegada. Descubra se a operação é cross-docking, distribuição de estoque próprio ou ambos. O primeiro exercício acompanha volumes previamente destinados a cada loja.
2. Faça o acordo sobre unidades por SKU. Peso pode ter até três casas; caixa e unidade são inteiras. Registre conversões por embalagem, fator e vigência se a rede compra em caixas e entrega em unidades. Não some kg e caixas. Para recebimento central com rateio, modele lote e saldo não alocado, preserve a quantidade recebida e registre cada alocação sem duplicar o recebimento.
3. Crie o projeto privado em Java 21 e Maven. Aproveite a estrutura deste módulo e o importador de `artefatos/base-java`. Configure o tema da rede pelo [orquestrador mestre](../AGENTS.md). Comece com a fila por CD, loja, demanda e SKU. Use origem e instante para explicar diferenças entre coletas.
4. Para múltiplos usuários, implemente persistência transacional, autenticação, papéis e filtros de acesso por unidade. O Comercial abre a demanda; a Conferência registra entrada e separação; a Logística atribui rota/docas e registra expedição; a Loja confirma o recebido; o fornecedor vê apenas as próprias entregas. Registre responsável de cada tarefa, prazo, horário efetivo, lote, validade e evidência conforme os processos da rede. Se houver coletor offline, gere o ID antes da sincronização e preserve a sequência de eventos.
5. Implemente exceções com a equipe: avaria, falta, sobra, substituição, recusa e devolução exigem motivo, quantidade, documento e responsável. Mantenha a trilha original. Separe tempo em fila de tempo de execução e meça entregas no prazo e completas por destino quando houver janela prometida e horário confirmado. Para carga mista, distribua por romaneio e preserve a origem física.
6. Para integrar ao [ERP](../criar_ERP_com_IA/AGENTS.md), faça o de/para entre filial, SKU, unidade, linha do pedido e linha da demanda. A operação do CD pode ser transferência interna ou recepção de compra. O mesmo volume só deve gerar uma entrada no ERP. A confirmação física da loja segue um fluxo próprio de conciliação com o documento fiscal.

## Contrato e aceite

A entrada contém rede, modulo=cd e eventos. Todos trazem id, instante ISO 8601 com fuso, origem, responsável, CD, loja, demanda, SKU, unidade e quantidade. Os nomes exatos constam no [exemplo](src/main/resources/exemplo.json). A sequência é DEMANDA → RECEBIMENTO → SEPARACAO → EXPEDICAO → CONFIRMACAO_LOJA. Um evento de etapa informa **o incremento**, por exemplo duas caixas que acabaram de chegar. Se o ERP envia saldos acumulados, derive os incrementos comparando posições privadas antes da importação.

O volume acumulado de cada etapa deve caber no volume já liberado na anterior. Uma demanda parcialmente expedida pode ter volumes simultaneamente em separação, em trânsito e pendentes de recebimento. Uma linha conclui quando a loja confirma todo o previsto. A posição da rede fica na máquina; cada importação confirma o lote inteiro ou preserva o histórico anterior.

Teste a demanda de 20 caixas em cinco etapas, a entrega integral em kg, uma reimportação, uma unidade divergente e uma expedição superior ao separado. Reinicie e compare os totais. Na versão multiusuário, faça duas confirmações concorrentes e recupere uma sincronização interrompida. Entregue o comando de instalação, a origem dos saldos e o roteiro de abertura do próximo turno.
