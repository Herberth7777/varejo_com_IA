# Crie um ERP de varejo com IA e Java

Comece por uma compra que a sua equipe consegue conferir de ponta a ponta. No exemplo, a loja pede 20 pacotes a R$ 12,50, recebe 16, confere uma fatura de R$ 200 e registra um pagamento de R$ 80. O painel mostra **4 pacotes a receber** e **R$ 120 a pagar**.

## Peça à sua IA

> Leia o roteiro deste especialista. Quero criar do zero um ERP em Java para a minha rede. Comece por compras, estoque e fornecedores. Faça a demonstração com dados fictícios, levante o que minha empresa já tem e monte a primeira versão com meu plano de implantação. Vamos habilitar as integrações de que realmente precisamos.

[Instruções para a IA](AGENTS.md) · [O que a empresa precisa providenciar](REQUISITOS.md) · [Arquivo da compra fictícia](src/main/resources/exemplo.json)

## Abra a primeira versão

Instale um JDK 21 ou superior e Maven 3.9.x. Execute na **raiz do repositório**. O Maven precisa de internet na primeira compilação. A demonstração roda localmente sem conta, certificado ou chave de API.

```sh
mvn -pl criar_ERP_com_IA -am package
java -jar criar_ERP_com_IA/target/erp.jar --demo
```

Abra **http://127.0.0.1:8181/** no navegador. Para testar uma atualização, copie o JSON de exemplo e deixe apenas um evento novo do tipo `RECEBIMENTO`, com o mesmo pedido, filial e SKU, `id` novo, origem, instante posterior e quantidade 4. Importe-o pelo painel. O pedido passa a 20 recebidos, a fatura continua em R$ 200 e o saldo continua em R$ 120. Reenviar o mesmo lote preserva os totais.

Para iniciar uma rede vazia, encerre com Ctrl+C e rode `java -jar criar_ERP_com_IA/target/erp.jar --rede minha-rede`. Identifique o arquivo com `"rede": "minha-rede"` e `"modulo": "erp"`. Confirme a logo com o [roteiro mestre](../AGENTS.md). O histórico fica em `local-java/minha-rede/erp/`. Reabrir o programa na raiz recupera os lançamentos. O pagamento da demonstração registra uma baixa local.

## Consulte implementações brasileiras e internacionais

```sh
java criar_ERP_com_IA/referencias/ConsultarReferencias.java
```

O comando busca três arquivos públicos de revisões fixadas no GitHub e compara o SHA-256 com o [manifesto de origem](referencias/manifesto.txt). O agente pode estudá-los em `local-java/referencias/`. O roteiro explica como aproveitar cada referência. A consulta é opcional para executar a demonstração.
