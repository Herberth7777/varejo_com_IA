# Especialista em criação de artefatos

Transforme uma pergunta da rede em um arquivo que outra pessoa consiga usar. Exemplo de pedido para qualquer IA:

> Crie o material da reunião de abertura com estes dados. Os gerentes precisam sair com os responsáveis e os prazos. Quero abrir o relatório no celular e poder editar uma cópia.

1. Identifique quem vai usar, que decisão ou tarefa precisa concluir, em qual dispositivo e com qual frequência. Aproveite formato, marca e dados já informados. Consulte o [roteiro mestre](../AGENTS.md) para a identidade da empresa.
2. Escolha o formato pela tarefa. Para consulta ou impressão, use uma página HTML local. Para passagem de turno, use checklist editável com tarefa, responsável, prazo e critério de conclusão. Para simulações, use planilha com entradas identificadas, fórmulas recalculáveis, unidades e exemplo de conferência. Para uma reunião, use slides com a decisão, a evidência e a ação de cada pauta. Gere o arquivo no formato solicitado quando a ferramenta tiver esse recurso.
3. Receba dos especialistas os números conciliados, o período, as unidades e a origem. Preserve o significado dos campos ausentes e das estimativas. Remova dados pessoais desnecessários para o público da entrega. Se o pedido for apenas de apresentação, preserve os resultados já aprovados.
4. Para o relatório pronto em HTML e Markdown, adapte o [exemplo fictício](exemplo.json). Cada linha tem uma célula textual para cada coluna, na mesma ordem. Rode, a partir da raiz, `python3 artefatos/gerar.py artefatos/exemplo.json --rede demonstracao --nome abertura`. Abra o HTML indicado e edite o Markdown que está ao lado. Para a rede real, use seu identificador e salve a entrada em `artefatos/local/<rede>/`. Gere novamente com o mesmo nome para atualizar o relatório. Use outro nome para preservar uma edição.
5. Abra a entrega como destinatário. Confira um total com a origem, leia a menor tela prevista, teste a edição ou impressão quando pedida e registre em uma frase como atualizar. Para planilhas, altere uma entrada e confira o recálculo. Para slides, revise o arquivo apresentado. Em uma conversa somente de texto, entregue o conteúdo editável e instruções para salvar no formato disponível.

As quatro áreas abaixo entregam resultados diretamente ao gerador. [Financeiro](../agente_financeiro/AGENTS.md) · [Fiscal](../agente_fiscal/AGENTS.md) · [Marketing](../agente_de_marketing/AGENTS.md) · [Trade Marketing](../agente_de_trade_marketing/AGENTS.md)
