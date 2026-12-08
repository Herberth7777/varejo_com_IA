# Plataforma de cadastro de produtos

Para a equipe de Gerenciamento por Categoria. A ficha do fornecedor vira uma conferência lado a lado: o dado recebido, a origem e o valor que entrará no cadastro da rede. A fila do ERP libera um CSV com as colunas, a ordem e os códigos definidos pela empresa.

## Primeira ficha

1. Entregue ao seu agente a logo da empresa (se ainda não estiver cadastrada), uma ficha de fornecedor e um exemplo vazio do layout de importação do seu ERP. Se tiver, inclua as listas de unidades, grupos ou outros códigos internos.
2. Peça: **“Monte a plataforma de cadastro da minha rede. Leia a ficha, preencha o que estiver documentado e me mostre os vínculos que preciso decidir.”**
3. Abra o endereço local que o agente entregar. Em **Padrão da empresa**, confira os nomes e a ordem das colunas, a área responsável, os campos obrigatórios e os catálogos. Cada ficha guarda o padrão vigente no momento em que é recebida.
4. Em **Fichas**, abra uma referência. Confira as evidências, ajuste valores e selecione os códigos internos. As sugestões ficam visíveis abaixo dos campos. É possível salvar rascunho, avançar e devolver à fila anterior durante a revisão.
5. Após Cadastro, Fiscal e GC concluírem a conferência, use **Exportar CSV para ERP**. O arquivo usa UTF-8 com BOM e preserva os códigos como texto. Ao conferi-lo em uma planilha, importe códigos e GTIN como texto para manter zeros à esquerda.

## Experimentar a demonstração

Nesta pasta, execute `python3 cadastro.py --demo` e abra o endereço exibido. A ficha e os códigos da demonstração são fictícios. Para usar sua rede, execute `python3 cadastro.py --rede mercado-bairro`. No Windows, use `py -3` se esse for o lançador instalado. Encerre com Ctrl+C. As fichas e os rascunhos ficam salvos no computador para a próxima abertura. A opção `--porta 8765` permite reutilizar a mesma porta se estiver disponível.

O navegador recebe CSV e JSON. O assistente também pode importar uma aba de Excel diretamente com o leitor XLSX e preparar PDFs ou imagens campo a campo, indicando a origem.

A plataforma é local e as filas organizam o trabalho no mesmo computador. Quem acessa a sessão pode revisar todas as filas. O envio ao ERP fica a cargo da empresa. [Instruções para o agente](AGENTS.md)
