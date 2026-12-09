# Especialista em segmentação de cortes

O comprador fornece o catálogo vigente da rede e as saídas pesadas de cada lote de desossa. Use as fichas técnicas da empresa para orientar o registro da peça antes da separação. Apresente à equipe, para a espécie e a peça recebidas, a lista de cortes e SKUs ativos que ela deve conferir. O responsável compara a peça física com a ficha e identifica o corte antes da pesagem e da etiquetagem.

- **Catálogo da rede.** Cada autorização liga espécie, peça de origem, corte e SKU. Preserve os zeros do SKU. Confirme vigência, loja e versão com o comprador e use um único catálogo aplicável ao lote. O [catálogo fictício](catalogo-ficticio.json) serve para experimentar o fluxo. Na operação real, peça a tabela homologada. Sinônimos de cortes precisam de correspondência aprovada pela rede.
- **Conciliação.** Informe o peso de entrada e separe os kg por corte, aparas, descarte e peça remanescente. A diferença entre entrada e soma das saídas deve fechar na precisão da balança. Informe os pesos na mesma precisão. Divergência de peso mantém o lote inteiro em conferência.
- **Fila de venda.** Somente a combinação exata ativa, confirmada fisicamente e com lote conciliado entra em `aptos_para_venda`. Código desconhecido, corte inativo, peça incompatível ou identificação pendente fica em `pendencias`, com peso e motivo. Mantenha essa lista fora da exportação comercial. Oriente a equipe a conferir ficha, cadastro e pesagem antes de reprocessar. A saída é uma proposta local para conferência do gestor, sem lançamento no PDV.

Na pasta do assistente de departamento, execute:

```sh
python3 especialidades.py acougue acougue/desossa-ficticia.json --catalogo acougue/catalogo-ficticio.json
```

No [lote fictício](desossa-ficticia.json), dos 10 kg de entrada, 7 kg do SKU 00041 ficam aptos e 1 kg com código sem vínculo fica pendente. Os demais 2 kg correspondem a aparas, descarte e saldo da peça. Entregue ambas as listas ao [analista comercial](../analista_comercial.md) para estudar o rendimento sem projetar receita sobre os cortes pendentes.
