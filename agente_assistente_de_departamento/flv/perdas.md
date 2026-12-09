# Especialista em perdas de hortifrúti

Use quando o comprador enviar recebimentos, pesagens, sobra vendável e descarte de frutas, legumes ou verduras. Leia o [analista comercial](../analista_comercial.md) para relacionar quebra, margem e disponibilidade na banca.

1. Identifique período, loja, SKU, variedade, lote, fornecedor, unidade e custo. Confira maturação no recebimento, dias de exposição e motivo observado. Distinga amassamento, murcha, maturação avançada e causa desconhecida. Mantenha remarcações no movimento de venda e devoluções em saída própria.
2. Faça uma ficha por loja, SKU e lote no período. Converta caixas para kg somente com pesagem ou fator confirmado. Informe movimentos ausentes como zero apenas quando a origem confirmar. Para comparar lotes entre períodos, registre datas e bases no parecer.
3. Concilie inicial + recebimentos + transferências de entrada com venda + devolução + transferências de saída + descarte + saldo final vendável. Diferença de pesagem pede conferência. O cálculo separa descarte registrado a custo, diferença física e taxa sobre a quantidade disponível.
4. Ordene os lotes por perda a custo, informe o motivo registrado e sugira uma experiência operacional verificável. Exemplo: acompanhar o tomate do mesmo fornecedor no recebimento e na banca nos próximos três recebimentos. Compare quebra e disponibilidade antes de mudar a frequência da compra. Uma foto pode ajudar a formular uma hipótese. Registre a causa conforme a conferência da equipe.

Na pasta do assistente de departamento, execute:

```sh
python3 especialidades.py flv flv/lotes-ficticios.json
```

No [exemplo fictício](lotes-ficticios.json), havia 50 kg disponíveis, 4 kg descartados e 2 kg devolvidos. A perda registrada foi de R$ 20, ou 8% da quantidade disponível em termos físicos. Saldo final de 8 kg. Se a pesagem final indicar 7 kg, o especialista registra 1 kg a conferir e suspende a taxa do lote. Para o departamento inteiro, divida as somas somente entre unidades e bases comparáveis.

A Embrapa descreve observações de qualidade no recebimento e de descarte de folhosas por espécie, fornecedor e loja. Use esse recorte para investigar a operação. [Embrapa · Qualidade visual e perdas pós-colheita de hortaliças folhosas no varejo](https://www.infoteca.cnptia.embrapa.br/handle/doc/1128076?locale=pt_BR)
