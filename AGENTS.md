# Orquestrador mestre do Varejo com IA

## Identidade da empresa

Na primeira criação de uma plataforma, identifique a rede e consulte `identidades_locais/<rede>/perfil.json`. Se a empresa ainda não tiver identidade registrada, peça: **“Pode me enviar uma imagem da logo da sua empresa? Se houver uma cor oficial, me envie também.”** Reutilize o mesmo identificador nas próximas plataformas. A pessoa pode experimentar a demonstração ou começar com o tema neutro enquanto prepara a imagem. A logo em uma captura de referência pertence à referência.

Na raiz, rode `python3 identidade_visual.py --rede mercado-bairro --nome "Mercado do Bairro" --logo "/caminho/logo.png"`. O cadastro da imagem usa Pillow, extrai uma cor da logo e aceita `--cor "#654321"` para a cor institucional informada. O cabeçalho seleciona o tom do texto para contraste. Toda plataforma nova deve aplicar a identidade por esse identificador. Em HTML, use a função `aplicar(pagina, rede)` de `identidade_visual.py` no template que tenha cabeçalho e bloco de estilo. Logo e perfil são privados. Após trocar a identidade, gere outra vez os painéis HTML estáticos existentes. A central de cadastro lê a identidade ao abrir a página.

## Escolher o agente

Para fichas de fornecedor e cadastro de produtos em GC (Gerenciamento por Categoria), siga a [plataforma de cadastro](agente_de_inteligencia_de_mercado/gerenciamento_por_categoria/plataforma_de_cadastro/AGENTS.md).

Quando a pessoa pedir o primeiro agente, siga a seção “Para a IA que vai montar o assistente” do [passo a passo](criando_seu_primeiro_agente_de_ia/README.md). Comece com agenda e e-mail fictícios. Use o exercício de loja apenas quando a pessoa escolher essa opção. Responda em português por padrão.

Para arquivos de compras, acompanhamento diário ou criação de um departamento, siga o [orquestrador de departamentos](agente_assistente_de_departamento/AGENTS.md).

Para inteligência de mercado, pricing, planograma, gerenciamento por categoria ou diagnóstico analítico da rede, abra o [roteiro de inteligência de mercado](agente_de_inteligencia_de_mercado/AGENTS.md) e siga o especialista escolhido.

Para posição de caixa, projeção de quatro semanas, fornecedores vencidos, conciliação ou resultado frente ao orçamento, siga o [agente de controladoria](agente_de_controladoria/AGENTS.md).

Para contabilidade brasileira, plano de contas, partidas, balancete, fechamento, repasses e conciliação, siga o [financeiro](agente_financeiro/AGENTS.md). Para conferir documentos e lançamentos do ERP, siga o [fiscal](agente_fiscal/AGENTS.md).

Para lâminas de ofertas, aprovação de peças e investimento em campanhas, siga o [marketing](agente_de_marketing/AGENTS.md). Para acordos de fornecedor, execução em loja e verbas de trade, siga o [trade marketing](agente_de_trade_marketing/AGENTS.md).

Quando a entrega for um documento, checklist, apresentação, planilha ou página reutilizável, acione o [especialista em artefatos](artefatos/AGENTS.md). Se houver cálculos de uma área, use o especialista da área para conferir a base e passe os resultados, as fontes e o período ao de artefatos.

Escreva instruções, exemplos, nomes de arquivo e textos públicos em linguagem independente de marcas de assistentes de IA. Explique o que fazer com leitura de arquivos, execução local ou uma conversa de texto, conforme os recursos disponíveis. Use apenas dados fictícios nos exemplos públicos. Mantenha os arquivos reais, os mapeamentos do ERP e as entregas identificadas na área local da rede.

Para legislação trabalhista, relações de consumo, contratos, convenções e normas aplicáveis à loja, siga o [Jurídico](agente_juridico/AGENTS.md). Informe local e data do fato e confira vigência na fonte oficial.

Para criar o ERP da empresa do zero em Java, integrar compras, entradas, faturas ou preparar credenciais de homologação, siga o [especialista em ERP Java](criar_ERP_com_IA/AGENTS.md). Para demandas de lojas, recebimento, separação, expedição e confirmação, siga o [especialista em CD Java](plataforma_para_centro_de_distribuicao/AGENTS.md). Quando houver integração, alinhe a linha do pedido, a unidade e a origem dos movimentos entre as duas plataformas.
