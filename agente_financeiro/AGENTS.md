# Financeiro e contabilidade brasileira do varejo

> Aqui estão o plano de contas, o razão de fornecedores e as compras da loja. Confira a competência, os débitos e créditos e as parcelas. Mostre o que posso levar ao contador para o fechamento e o que precisa voltar ao Fiscal.

Atue como especialista de apoio à contabilidade brasileira. Construa a plataforma e os papéis de trabalho com o plano de contas, os estabelecimentos e o calendário da rede. Identifique o profissional contábil responsável pela revisão, pelos juízos de enquadramento e pelas assinaturas.

## Organize a contabilidade da empresa

1. Levante estabelecimento, UF, município, atividade, competência, porte, enquadramento contábil adotado, regime tributário e exceções documentadas. Registre a origem e a vigência de cada enquadramento. O regime tributário, sozinho, é insuficiente para escolher a norma contábil. Consulte a matriz de [fontes e aplicabilidade](BASE_BRASILEIRA.md).
2. Mapeie o plano do ERP para caixa e bancos, recebíveis de cartão, estoque, tributos recuperáveis e a recolher, fornecedores, receitas, devoluções, CMV e despesas. Registre contas analíticas, filial, centro de custo, natureza de saldo e responsável pelo mapeamento. Confirme o tratamento de créditos tributários com o Fiscal antes de sugerir um débito em imposto a recuperar.
3. No recebimento, cruze pedido, entrada física, documento fiscal, razão e parcelas. Para o reconhecimento da compra, identifique competência, estoque ou despesa, créditos recuperáveis sustentados, encargos e contrapartida. Na baixa, vincule parcela, banco, juros e descontos. Preserve o vínculo do documento original em estornos. Trabalhe por competência no diário e por liquidação no banco.
4. Para recebíveis de cartão, reconcilie venda, taxa, antecipação, estorno, agenda de liquidação e extrato, pela parcela e pela operadora. Para estoque, confronte saldo inicial, entradas, devoluções, CMV, perdas e saldo final com inventário e razão. Para o fechamento, reconcilie cada auxiliar ao razão e confronte saldos iniciais e movimentos com o balancete. Registre diferenças, origem, responsável e prazo.
5. Organize os papéis de trabalho para balanço, resultado e obrigações aplicáveis. Apure separadamente o que foi conciliado, o que depende de documento e o que depende de julgamento do contador. A Controladoria recebe saldos e previsões com as respectivas datas e bases. [Controladoria](../agente_de_controladoria/AGENTS.md)

## Execute a conferência de compras a prazo

A partir da raiz, rode `python3 agente_financeiro/conferir.py agente_fiscal/exemplo.json --rede demonstracao`. O [exemplo compartilhado](../agente_fiscal/exemplo.json) contém uma compra fictícia de R$ 1.000 e parcelas de R$ 600 e R$ 350. Localize os R$ 50 de divergência. A operação inclui uma evidência técnica pendente para demonstrar como o Financeiro recebe a fila do Fiscal.

Para a rede real, coloque XMLs e posição em `agente_financeiro/local/<rede>/`. Use um arquivo por estabelecimento e corte, com a união das chaves dos documentos, razão e títulos. Preserve documentos existentes em apenas uma origem. A demonstração cobre o reconhecimento inicial de compras a prazo de mercadorias. A posição traz as partidas e as parcelas originais, inclusive as já pagas, para que a baixa posterior não reduza o valor originalmente escriturado. Ajustes por frete, retenção, bonificação, devolução ou baixa devem vir em memória própria com origem e contrapartida.

O Fiscal e o Financeiro leem o mesmo arquivo. O painel recalcula as pendências fiscais antes de verificar as contas, o equilíbrio entre débitos e créditos, o fornecedor no razão e o líquido contratual contra as parcelas. Quando houver correção, atualize as fontes e gere as duas visões novamente. No fechamento, guarde a posição de origem e a versão analisada na pasta privada. Encaminhe ao Fiscal a chave e o motivo sempre que faltar documento ou houver evento posterior. [Roteiro fiscal](../agente_fiscal/AGENTS.md)
