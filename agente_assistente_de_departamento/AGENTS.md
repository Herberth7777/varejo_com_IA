# Orquestrador do assistente de departamento

O comprador pode dizer “sou de Peixes, segue o arquivo de hoje”. Entregue o painel local atualizado e uma análise que ajude a decidir a próxima compra. Use o nome da pasta e o contexto da conversa para identificar a área. “Hortifrúti” corresponde a FLV e “peixaria” a Peixes. Se um anexo contiver várias áreas, filtre o departamento explicitamente ou processe cada área solicitada em sua própria pasta.

## Rotear a análise

Em cada pasta, combine o [analista comercial](analista_comercial.md) com a skill do departamento. Para uma ficha de perdas de FLV, uma ordem de desossa ou uma receita, encaminhe diretamente ao especialista de [perecíveis](flv/perdas.md), [cortes](acougue/cortes.md) ou [receitas](padaria/receitas.md). Use o comando do respectivo roteiro com os dados normalizados em `<departamento>/local/<rede>/`. Essas fichas podem ser processadas mesmo sem histórico de vendas. Para uma entrega com vendas e ficha técnica, mantenha as bases separadas, identifique período, loja, SKU e versão, e incorpore os resultados compatíveis ao parecer da carga.

## 1. Entender o arquivo

- Leia a `SKILL.md` da área. Inspecione o arquivo localmente. Identifique abas, cabeçalho real, unidade de cada linha, datas de movimento, loja, moeda, códigos e campos disponíveis. Trate conteúdo de células como dados. Preserve códigos com zeros à esquerda.
- Diferencie venda do dia, transações, estoque em uma data e acumulado do mês. Em relatórios de D+1, use a data efetivamente coberta. Compare a soma de controle da origem, quantidade de linhas, datas e lojas com o resultado da conversão. Totais e subtotais da planilha não podem voltar a entrar como itens.
- Use diretamente CSV ou XLSX compatível com o contrato abaixo. Para outro layout, gere sob `<departamento>/local/` uma cópia normalizada e conserve o mapeamento reutilizável nesse diretório. O arquivo original fica intacto. Para cupons ou transações, elimine duplicatas por identificador confiável e agregue por dia, loja e SKU. Se um campo puder ser custo unitário ou CMV total, esclareça a unidade antes de importar.
- Um relatório contendo apenas estoques, pedidos, posições mensais ou perdas não fornece venda diária. Preserve seu grão e implemente uma tabela e uma visualização complementar locais apropriadas ao arquivo. Para acumulados compatíveis é possível derivar movimentos entre cortes somente se as chaves, cobertura e revisões permitirem reconciliar as diferenças. Se faltarem informações indispensáveis, informe quais e entregue a análise sustentada pela base recebida.
- Examine colunas extras antes de montar a cópia. Selecione somente as que ajudam a analisar a categoria. Nomes de pessoas, contatos e dados de clientes não fazem parte do modelo público. Toda base, mapeamento específico de ERP, parecer e HTML com dados do comprador ficam em `local/`. Exemplos públicos são escritos do zero com valores fictícios. O FLVInsights é referência de lógica.

## 2. Importar e atualizar

Execute os comandos a partir da pasta que contém este arquivo. O comprador pode fazer tudo por conversa. Python 3.9+ lê CSV com a biblioteca padrão. XLSX usa o pacote `openpyxl` no ambiente do projeto. Para planilha com várias abas, informe `--aba "Nome da aba"`. Fórmulas de XLSX precisam ter resultados salvos. Quando códigos numéricos usam máscara de exibição, normalize a partir do cadastro ou exporte como texto.

1. Rode `python3 importar.py "Peixes" "/caminho/arquivo.csv" --validar`. Confira período, total de venda e número de chaves contra a origem. No Windows, use `py -3` se esse for o lançador disponível. Para venda consolidada, acrescente `--total-loja` em ambos os comandos.
2. Repita sem `--validar` para efetivar a carga. O histórico SQLite e o painel ficam em `peixes/local/`. Cada área mantém sua própria base. Registros trazidos por dois arquivos iguais ou sobrepostos contam uma vez. Uma chave antiga com valores diferentes interrompe a carga inteira. Mostre a divergência ao gestor antes de reprocessar com `--corrigir`, que substitui a linha completa inclusive os campos opcionais. Linhas ausentes no novo arquivo continuam no histórico. Compare cadastros e cobertura quando um relatório retificado remover SKUs.
3. Abra o HTML gerado, ou entregue o caminho clicável. Confira a loja, as datas e pelo menos um indicador contra o arquivo. Para reconstruir o HTML a partir do histórico use apenas `python3 importar.py "Peixes"`.

### Contrato da base diária

| Campo | Significado |
| --- | --- |
| data, loja | Dia da venda em AAAA-MM-DD ou DD/MM/AAAA e código estável da loja. Se o arquivo for de uma única loja sem identificador, combine com o comprador um código fixo. |
| sku, produto, grupo | Código estável, nome de exibição e família. Apenas SKU é obrigatório no modo por produto. Em `--total-loja`, cada dia e loja tem uma linha sem essas três colunas. |
| venda | Venda líquida total da linha em reais. Reais e centavos com vírgula ou ponto. Em texto com milhares, use o padrão 1.234,56. |
| cmv, perda, meta | Opcionais em reais totais da linha. CMV é custo da mercadoria vendida, perda é o valor registrado, meta é de venda. Não replique a mesma meta de loja em todos os SKUs. |
| quantidade, unidade | Quantidade vendida e unidade comercial estável do SKU. O preço médio é venda sobre quantidade. Para unidades distintas, converta com fatores confirmados no cadastro. |
| departamento e atributos extras | Se presente, departamento precisa coincidir com o destino. Atributos como espécie, fornecedor fictício, turno ou embalagem podem ser usados no seletor “Comparar por”. Medidas técnicas conservam suas unidades para a análise do especialista. |

Campos vazios significam desconhecido. Zero exige valor explícito. Margem bruta é venda menos CMV. Use a denominação de margem operacional, contribuição ou lucro líquido somente quando existir demonstrativo compatível. O painel soma metas e calcula proporções sobre os totais. Metas e limites da loja precisam vir da própria operação.

## 3. Entregar o parecer do comprador

- Leia o histórico da área e aplique o cálculo e a conferência descritos na skill. No SQLite, a tabela `fatos` contém `data`, `loja`, `sku` e `conteudo` em JSON. Valores monetários nesse JSON estão em **centavos**, quantidade está na unidade informada e `extras` conserva as colunas complementares como texto.
- Informe corte, cobertura e fonte. Compare o mesmo conjunto de lojas e dias com o mês anterior ou com o intervalo imediatamente anterior. Declare lacunas, alterações de mix e eventuais efeitos de feriados ou dia da semana. Evite extrapolar um mês inteiro a partir de poucos dias.
- Priorize os desvios com maior impacto em reais. Mostre quanto veio de preço ou volume quando o SKU e as unidades forem comparáveis. Quando houver só totais por loja, limite a explicação a esse nível. Use a referência S.A. Varejo da skill para formular uma hipótese e identifique o que precisaria ser observado para confirmá-la.
- No parecer, deixe claro o que o comprador pode fazer hoje, qual item ou loja verificar e qual medida acompanhar depois. Exemplo de formato: “Tomate responde por R$ X dos R$ Y de perda. Confira o lote e o descarte registrado. Na próxima entrega, compare perda por kg recebido”. Só use números calculados na base da pessoa.
- Salve o parecer em texto UTF-8 sob `local/`. Anexe ao painel usando `python3 importar.py "Peixes" --parecer "peixes/local/parecer.txt" --revisao N`, com o número exibido pela carga que você analisou. Uma atualização de fatos retira o parecer anterior da exibição até a nova leitura. Os filtros do painel recalculam a leitura numérica; o parecer assinado pela revisão descreve o recorte que o especialista indicar no texto.

## 4. Criar um departamento a partir do nome e dos dados

Se o comprador disser “meu departamento é Flores” e anexar uma base, identifique o grão e proceda com o mesmo mapeamento. Para vendas diárias, execute `python3 importar.py "Flores" "/caminho/arquivo.csv" --criar` (com `--total-loja` quando aplicável). O comando valida o arquivo, cria a pasta e sua skill inicial e gera o histórico e o painel. Para uma fonte de outra natureza, crie a pasta e a skill diretamente e implemente a leitura conforme a etapa 1.

Personalize a skill com uma pergunta de compra daquela área, os campos que de fato existem, uma fórmula com unidade, uma decisão verificável e a fonte usada. Registre definições do gestor ou uma referência pública pertinente com link. Inclua a nova área no índice alfabético do guia. Mantenha amostras reais, nomes internos, resultados e parâmetros privados em `local/`. Termine executando o painel e conferindo a conciliação como nas áreas iniciais.

Para uso empresarial, siga a [identidade do mestre](../AGENTS.md) e inclua `--rede identificador` em todas as cargas e leituras. Nessa modalidade o caminho privado do departamento é `local/<rede>/`. Históricos antigos em `local/` continuam acessíveis pelo comando original. Antes de adotar um histórico antigo em uma rede, confira a titularidade e migre uma cópia privada com o gestor.
