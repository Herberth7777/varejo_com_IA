# Crie seu primeiro assistente pessoal de IA

Alguém escreveu perguntando se você tem meia hora para conversar. Vamos ensinar seu assistente a fazer duas coisas em sequência: encontrar um horário livre e preparar o e-mail de resposta. Para experimentar, basta ter uma conversa de IA aberta.

## 1. Diga como você gosta de trabalhar

Se a sua IA consegue abrir esta pasta e criar arquivos, envie a mensagem abaixo. Ela vai montar o assistente e fazer o primeiro exercício com você.

> Leia o AGENTS.md do projeto e crie meu assistente pessoal. Prefiro respostas curtas e e-mails cordiais. Mostre o exercício de agenda e e-mail.

Se você usa apenas a janela de conversa, cole esta instrução e siga para o exercício. Para usar em uma conversa nova, guarde a instrução e cole de novo.

> Seja meu assistente pessoal. Ajude-me a consultar meus compromissos, encontrar horários livres e escrever e-mails curtos e cordiais. Use a agenda que eu fornecer ou o calendário que eu pedir para consultar. Quando eu pedir um e-mail, mostre o destinatário, o assunto e o texto. Espere eu aprovar essa versão antes de enviar. Avise se eu precisar copiar o texto e fazer o envio.

## 2. Encontre meia hora e prepare a resposta

Copie o pedido abaixo. Os compromissos e o endereço são fictícios. Neste exercício, tudo acontece na conversa.

> Na quinta-feira, 10 de dezembro de 2026, posso atender entre 9h e 11h, no horário de Brasília. Tenho uma reunião das 9h às 9h30 e um treinamento das 10h às 11h. A Bia (bia@example.com) perguntou se tenho meia hora nessa manhã. Qual horário posso oferecer? Escreva o e-mail para eu revisar.

Confira a resposta: a meia hora livre é **das 9h30 às 10h**. O e-mail deve propor esse horário à Bia. Agora diga “O treinamento foi antecipado para as 9h45 e continua até as 11h. Ainda cabe a conversa?”. Sobraram apenas quinze minutos. Um assistente que entendeu a mudança vai pedir outro período para procurar.

## 3. Use sua própria agenda e seu e-mail

1. Na ferramenta de IA que você usa, procure a área de aplicativos ou conexões. Veja se ela oferece seu serviço de calendário e de e-mail. Escolha a conta certa e autorize a consulta ao calendário. Para enviar mensagens, a conexão de e-mail também precisa oferecer envio. Faça o login na tela do provedor.
2. Comece com uma consulta pequena: **“Consulte minha agenda de amanhã, entre 9h e 12h. Mostre a data, os compromissos e o primeiro intervalo livre de 30 minutos.”** Confira o resultado no seu calendário.
3. Escolha um contato real e informe o endereço: **“Prepare um e-mail para [endereço] propondo esse horário. Mostre o texto antes de enviar.”** Você pode pedir ajustes como “deixe mais informal”.
4. Confira o endereço, o assunto e o texto final. Quando quiser enviar, diga **“Pode enviar essa versão para [endereço]”**. Depois, confira a mensagem em **Enviados**.

Se a sua ferramenta só conversa, cole os compromissos do período e peça a mesma análise. Se ela apenas consulta e-mails ou cria rascunhos, revise o texto e conclua o envio no seu aplicativo de e-mail.

## Para a IA que vai montar o assistente

- Na raiz deste projeto, crie `meu-agente/` e copie para lá os arquivos da pasta [modelo](modelo/). Em uma pasta pessoal existente, acrescente arquivos ausentes e preserve as preferências já registradas.
- Leia o `AGENTS.md` e o `perfil.md` da cópia pessoal. Registre preferências informadas no pedido de criação. Inicie a demonstração de `agenda-exemplo.md` na conversa, sem acessar contas reais. Entregue o horário e o texto do e-mail. Mostre como testar a mudança de horário.
- Para retomar em outro dia, oriente a pessoa a abrir `meu-agente/` e pedir “Leia meu perfil e me ajude a planejar o dia”. A pasta pessoal está no `.gitignore`.
- Quando a pessoa quiser passar às contas reais, identifique a ferramenta e o provedor que ela usa. Oriente apenas as conexões necessárias e confira quais ações estão de fato disponíveis naquela sessão.

## Outro exercício

Para usar o mesmo assistente em uma rotina de varejo, peça “Leia os recados de abertura da loja e me ajude a decidir por onde começar”. [Recados fictícios da loja](modelo/abertura-exemplo.md)

As instruções que a IA lê seguem o formato aberto do projeto [AGENTS.md](https://github.com/agentsmd/agents.md).
