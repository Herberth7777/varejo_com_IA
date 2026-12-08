# Crie um acompanhador de centro de distribuição em Java

Abra a fila de uma demanda e veja onde estão os volumes de cada loja. No exercício, o CD esperava 20 caixas de café, recebeu 18, separou 16, expediu 14 e a loja confirmou 12. O painel aponta **duas caixas em cada uma das quatro transições**. Uma segunda loja recebe 12,5 kg de banana e conclui a entrega.

> Leia o roteiro do CD e crie minha plataforma local em Java. Quero acompanhar a demanda por loja, a conferência, a separação, a expedição e a chegada. Veja quais campos já existem nos meus arquivos e me mostre as filas e os volumes pendentes.

[Instruções ao especialista](AGENTS.md) · [Lote fictício](src/main/resources/exemplo.json)

Com JDK 21 ou superior e Maven 3.9.x, execute na raiz deste repositório. A primeira compilação baixa as dependências.

```sh
mvn -pl plataforma_para_centro_de_distribuicao -am package
java -jar plataforma_para_centro_de_distribuicao/target/cd.jar --demo
```

Abra **http://127.0.0.1:8182/**. Para confirmar mais duas caixas, faça uma cópia do JSON fictício com apenas um novo evento `CONFIRMACAO_LOJA` da demanda D-01 e SKU CAFE-500. Use quantidade 2, unidade cx, origem, ID novo, responsável e instante posterior. Importe o arquivo. A coluna da loja passa para 14 e a pendência de confirmação dessa expedição desaparece. Reenviar o arquivo preserva a quantidade.

Para abrir outra rede, encerre com Ctrl+C e rode `java -jar plataforma_para_centro_de_distribuicao/target/cd.jar --rede minha-rede`. Use `"rede": "minha-rede"` e `"modulo": "cd"` nas entradas privadas. O programa recupera a posição em `local-java/minha-rede/cd/` quando iniciado novamente da raiz. A identidade cadastrada no [roteiro mestre](../AGENTS.md) aparece no cabeçalho.
