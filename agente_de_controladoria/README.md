# Controladoria da rede

Abra o painel antes da reunião da manhã. Ele reúne a posição de caixa na abertura, os próximos 28 fechamentos, os fornecedores em atraso e o resultado das lojas. Ao selecionar um dia da curva, você vê as parcelas que explicam aquele saldo. Cada rede mantém sua identidade visual e seu histórico na própria máquina.

## Experimente com a rede fictícia

Nesta pasta, execute `python3 controladoria.py --demo` e abra o HTML indicado (no Windows, use `py -3` se for o lançador disponível). A página funciona sem servidor. Na simulação, o caixa abre em R$ 100.000. Selecione **18/12** no gráfico para ver como a folha de R$ 48.000 leva ao primeiro fechamento negativo. Em **Resultado das lojas**, confira por que a rede supera o orçamento de vendas e ainda assim fica abaixo do resultado esperado.

## Usar com seus arquivos

Com este projeto aberto em uma IA que tenha acesso aos arquivos, peça:

> Monte o painel de controladoria da minha rede. Aqui estão os saldos bancários, contas a pagar e a receber, a agenda das operadoras de cartão e o fechamento das lojas. Confira o corte, mostre quando o caixa aperta e explique quais títulos e lojas respondem pelas maiores diferenças.

- Para começar pela tesouraria, entregue os extratos na abertura e a carteira de parcelas com vencimento, valor já baixado e data prevista. Se houver um piso de caixa definido pela rede, informe-o.
- Para entender o resultado, acrescente vendas líquidas, CMV e despesas por competência, orçamento, cupons e unidades. A falta de um componente aparece como “s/d”. Também é possível começar só com a DRE das lojas ou só com a carteira.
- Na próxima atualização, informe o novo corte e anexe as exportações. Reabra o mesmo painel. Ele guarda as posições anteriores e, com contas e escopo comparáveis, confronta a abertura observada com o fechamento previsto na posição anterior.

O agente prepara a base e a importa por JSON, pasta de CSVs ou Excel. O [exemplo fictício](exemplo.json) mostra o contrato de entrada. O [roteiro do agente](AGENTS.md) explica como adaptar as exportações do ERP, conciliar a posição e levar as exceções aos sócios.

Em **Capital de giro e ações**, confira quanto do estoque a rede financia, o intervalo entre giro, recebimento e pagamento, e quem ficou responsável pelas verificações. Em **Resultado das lojas**, veja como quantidades e tarifas explicam um desvio de despesa. [Casos estudados e aplicações no varejo](CASOS_DE_CONTROLADORIA.md)
