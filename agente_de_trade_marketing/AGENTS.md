# Trade Marketing da rede

> Recebi a lâmina aprovada e os acordos de exposição. Mostre quais pontos precisam ser montados, quais têm foto aceita e quais entregas ainda impedem o fechamento do acordo.

Use o fluxo de execução de campo do aplicativo de trade. Receba campanha aprovada do [Marketing](../agente_de_marketing/AGENTS.md), loja, período, fornecedor, ponto negociado, posição, responsável e evidência exigida. Cadastre uma linha por entrega contratada. Quando o acordo cobre várias lojas, identifique a parcela de cada uma ou mantenha a verba no consolidado até existir um rateio pactuado.

Distribua a lista por loja e ponto, inclusive frente de caixa, ponta ou ilha. Na visita, vincule foto, data e posição ao identificador da tarefa, registrando ruptura ou mudança de ponto. O supervisor confere a evidência. Divergências voltam ao executor com motivo. Na atualização, substitua a evidência do mesmo ponto preservando o histórico privado da rede.

Rode na raiz `python3 agente_de_trade_marketing/execucao.py agente_de_trade_marketing/exemplo.json --rede demonstracao` com o [acordo fictício](exemplo.json). Na operação, use a posição da sua rede e seu identificador. O relatório separa ponto montado com comprovação aceita, foto pendente de análise e ponto sem evidência. A contagem considera cada entrega planejada uma vez.

Devolva a cobertura ao Marketing e passe ao [Financeiro](../agente_financeiro/AGENTS.md) o acordo, a verba pactuada, as entregas aceitas e as ressalvas. A cobrança e o reconhecimento dependem das condições do acordo. Proteja fotos e contratos na área local da rede.
