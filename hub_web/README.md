# Hub de experiências com IA no varejo

Qualquer pessoa pode buscar um guia, baixar um exemplo e enviar um relato de uso com até dois anexos. A equipe revisa o material antes de publicá-lo. O acervo inicial vem de `guias.json`. Cada guia aponta para o roteiro de origem e identifica os exemplos demonstrativos.

## Configuração

Use Python 3.11, instale `requirements.txt` em um ambiente virtual e mantenha o checkout completo para que o carregador encontre os materiais do repositório. A aplicação WSGI é criada por `app.criar_app()`.

Defina `HUB_ENV_FILE` com o caminho absoluto do arquivo privado de configuração e `HUB_DATA_DIR` com uma pasta persistente fora do checkout e da raiz pública. No arquivo privado, configure `HUB_SECRET` com uma chave aleatória persistente. Restrinja o arquivo ao proprietário (modo 600). No PythonAnywhere, `pythonanywhere_wsgi.py` usa a estrutura abaixo. Selecione a virtualenv no painel Web e recarregue a aplicação após instalar uma versão.

```text
~/varejocomia_hub/
  .env
  .venv/
  projeto/hub_web/
  dados/comunidade.sqlite
```

## Revisar uma contribuição

No console privado do servidor, prepare a sessão uma vez.

```bash
cd ~/varejocomia_hub/projeto/hub_web
source ~/varejocomia_hub/.venv/bin/activate
export HUB_ENV_FILE=~/varejocomia_hub/.env
export HUB_DATA_DIR=~/varejocomia_hub/dados
flask --app app:criar_app pendentes
```

Substitua 42 pelo número do relato. Confira autoria, autorização de publicação, informações pessoais e conteúdo dos anexos na pasta privada. Para publicar, execute a última linha.

```bash
flask --app app:criar_app revisar 42 --destino ~/varejocomia_hub/revisao/42
flask --app app:criar_app moderar 42 publicar
```

Para recusar, use `flask --app app:criar_app moderar 42 recusar`. A recusa remove os anexos daquele envio do banco. Ao terminar a revisão, descarte as cópias de trabalho privadas.

## Armazenamento e cópia de segurança

Textos e anexos ficam no mesmo banco SQLite. Cada contribuição pode incluir até dois arquivos de 8 MiB em PNG, JPEG, WebP, PDF, CSV, JSON ou TXT. A aplicação converte as imagens para WebP e só libera downloads depois da publicação. Uma atualização do código reutiliza a pasta de dados.

Para copiar o banco com o site em uso, rode os comandos abaixo no console privado. O backup inclui os anexos. Guarde uma cópia em armazenamento privado independente do servidor. Guarde a configuração privada separadamente.

```bash
umask 077
cd ~/varejocomia_hub
mkdir -p backups
destino="backups/comunidade-$(date -u +%Y%m%dT%H%M%SZ).sqlite"
sqlite3 dados/comunidade.sqlite ".backup '$destino'"
sqlite3 "$destino" 'PRAGMA integrity_check;'
```

Para testar a restauração, use uma pasta separada, copie o backup para `comunidade.sqlite` e inicie outra instância com `HUB_DATA_DIR` apontando para essa pasta. Confira um guia e um download antes de considerar a cópia utilizável.
