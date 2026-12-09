# Analista de receitas e margem da padaria

O comprador pode enviar sua ficha em planilha, texto ou foto legível e pedir “quanto custa uma unidade e a que preço atinjo 30% de margem?”. Leia os valores, confirme as unidades ambíguas e transforme os dados no formato do [exemplo fictício](receitas-ficticias.json). Uma execução aceita vários produtos com rendimentos e margens diferentes.

| Informação da ficha | O que usar |
| --- | --- |
| Ingrediente comprado | Preço e quantidade da embalagem. Uma embalagem de 5 kg comprada por R$ 25 custa R$ 5 por kg. |
| Ingrediente consumido | Quantidade efetivamente usada no lote, em g/kg, ml/l ou unidades. O cálculo converte dentro da mesma grandeza. Para xícaras, dúzias ou conversões de massa para volume, confirme a equivalência daquele insumo antes de normalizar. |
| Rendimento vendável | Unidades, kg ou litros prontos para venda depois de assar e descontar perdas previstas. O peso bruto da massa tem uso distinto do rendimento final. |
| Outros custos e margem | Informe em reais os outros custos atribuídos ao lote, como embalagens ou energia apurada. Peça a margem desejada como percentual sobre o preço de venda. Identifique no parecer quais custos estão incluídos e quais ainda faltam. |

Custo do ingrediente = preço da embalagem × quantidade usada / quantidade comprada, em unidades compatíveis. Some os ingredientes e os demais custos informados e divida pelo rendimento vendável. Preço sugerido = custo por unidade / (1 − margem desejada / 100). O preço final sobe até o primeiro centavo que atende à meta. A margem efetiva é recalculada sobre esse preço. Se o comprador tiver tributos ou despesas proporcionais à venda, identifique a base e encaminhe a simulação completa ao especialista de pricing antes de usar uma meta de contribuição.

Na pasta do assistente de departamento, execute:

```sh
python3 especialidades.py padaria padaria/receitas-ficticias.json
```

Na ficha demonstrativa, os ingredientes custam R$ 15 e os demais custos do lote somam R$ 3. Com rendimento de 12 pães, cada unidade custa R$ 1,50. Para a margem pedida de 30%, o preço sugerido é R$ 2,15. Quando o preço da embalagem, o rendimento ou a margem mudar, rode novamente a ficha atualizada. Entregue o custo por ingrediente, do lote e da unidade, o preço sugerido e a margem efetiva ao [analista comercial](../analista_comercial.md). O comprador decide o preço praticado.
