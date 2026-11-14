# Deploy do MVP Zonari (Supabase, Azure App Service, GitHub Actions)

Passo a passo para publicar o MVP e deixá-lo com URL pública, HTTPS, deploy automático e alerta. Cada passo indica quem executa:

- **[DONO]**: ação manual no portal (Supabase, Azure, GitHub).
- **[CI]**: executado pelo workflow `.github/workflows/mvp.yml`.

Estado em 13/11/2026: o deploy está no ar desde 11/11/2026 em https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net, e o monitoramento (grupo de ações, regra 5xx e teste de disponibilidade) foi criado no portal em 13/11/2026 (seção 2.8).

Segredos (`DATABASE_URL`, `JWT_SECRET`, publish profile): nunca commitar, nunca colar em chat nem em print. Os valores vão só para os locais indicados abaixo.

## 1. Banco: Supabase [DONO]

1. Projeto já criado em 11/11/2026: `zonari` (ref `iojjqbrrftkdqtymdhaz`), organização FIAP, plano free, região **sa-east-1**. Como foi criado pelo conector, a senha do banco não foi exibida a ninguém: **redefinir** em Project Settings > Database > Reset database password e guardar num gerenciador de senhas.
   - Já aplicado (migration `schema_zonari_privado`): as tabelas do app ficam no schema **`zonari`**, fora do `public` que a Data API do Supabase expõe com a chave pública; `anon`/`authenticated` não têm acesso ao schema e o papel `postgres` usa `search_path = zonari, public`, então o `create_all` do backend cria tudo em `zonari`. Não mover tabelas para `public`.
2. No painel do projeto, clicar em **Connect** e copiar a connection string do **Transaction pooler** (porta **6543**).
3. Montar a URL com o driver do projeto. O `requirements.txt` usa `psycopg[binary]` (psycopg 3), então o prefixo tem que ser `postgresql+psycopg://`. Com `postgresql://` puro, o SQLAlchemy tenta o psycopg2, que não está instalado:

   ```
   postgresql+psycopg://postgres.<ref-do-projeto>:<senha>@<host-do-pooler>:6543/postgres
   ```

   Senha com caracteres especiais precisa de percent-encoding na URL.
4. Não gravar essa URL em nenhum arquivo do repositório. Ela entra só no App Setting `DATABASE_URL` (Azure, passo 2, item 5).

Observação: projetos free do Supabase pausam quando ficam inativos. Abrir o painel antes da correção ou da apresentação.

## 2. Azure [DONO]

Região: o Web App, o App Service plan e o Application Insights ficam em **East US**. A assinatura de estudante da FIAP tem política de regiões permitidas (southcentralus, northcentralus, eastus, southafricanorth, mexicocentral), e Brazil South é bloqueado. O Resource Group pode ficar em outra região permitida.

1. **Resource group**: criar `rg-zonari`. Região livre entre as permitidas.
2. **App Service plan**: nome `plan-zonari`, sistema Linux, tier **B1**, região East US.
3. **Web App**: nome `zonari-gs`, publicar como **Contêiner**, sistema **Linux**, no plano acima, região East US.
   - Aba **Contêiner**: desligar **Suporte a Sidecar**. O `azure/webapps-deploy@v2` troca a imagem no modo de contêiner único.
   - Origem: **Outros registros de contêiner**; acesso **Público**; servidor `https://ghcr.io`; imagem `gustavo-b017/zonari:latest`; comando de inicialização vazio. Sem credenciais, porque o pacote será público (passo 3.5).
   - Aba **Banco de dados**: não criar nada. O banco é o Supabase (passo 1).
   - **Proteger o nome de host padrão exclusivo**: se ligado, o domínio ganha sufixo (ex.: `zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net`), e não `<nome>.azurewebsites.net`. Anotar a URL que aparece em **Visão geral** do Web App: ela é a URL do MVP, usada nos passos 4.5 e no health check do workflow.
4. Na criação, em **Monitoramento**, criar um **Application Insights** (`appi-zonari`) na mesma região do Web App.
5. **Configuração > Configurações do aplicativo**: adicionar as variáveis abaixo e salvar (salvar reinicia o app).

   | Nome | Valor |
   | --- | --- |
   | `DATABASE_URL` | connection string do passo 1 |
   | `JWT_SECRET` | segredo com 32 caracteres ou mais, gerado com o comando abaixo |
   | `ZONARI_AMBIENTE` | `producao` |
   | `WEBSITES_PORT` | `8000` (porta em que o container escuta) |
   | `APPLICATIONINSIGHTS_CONNECTION_STRING` | connection string do Application Insights (página Visão geral do recurso) |
   | `OPENROUTER_API_KEY` | chave do OpenRouter (https://openrouter.ai/keys), para o resumo por IA e o chat. Opcional: sem ela as rotas `/api/ia` respondem 503 e a tela mostra "indisponível"; o resto do app funciona. Só aqui, nunca em arquivo do repositório |

   Gerar o `JWT_SECRET` (no seu computador):

   ```
   python -c "import secrets;print(secrets.token_urlsafe(48))"
   ```

   Trocar o `JWT_SECRET` depois invalida todos os logins. Não é preciso configurar a IA além da chave: o `Dockerfile` já copia `zonari_ia` e define `ZONARI_IA_PATH`. Não é preciso configurar a Visão: o `Dockerfile` já define `VISAO_PATH` e `TESSDATA_PREFIX`.
6. **Configuração > Configurações gerais**: **HTTPS Only** = Ligado e **Always On** = Ligado.
7. **Monitoramento > Verificação de integridade**: habilitar, com o caminho `/api/health`.
8. **Alertas** (criados em 13/11/2026, East US, grupo `rg-zonari`):
   - Grupo de ações `ag-zonari`, com a notificação `email-equipe` por e-mail (status Verificado).
   - Regra de métrica `alerta-5xx-zonari` no Web App `zonari-gs`: sinal **Http5xx** (Http Server Errors), agregação Total, **maior que 5**, janela de **5 minutos**, avaliada a cada 1 minuto, severidade 2 (Aviso), ação `ag-zonari`. Custo mostrado pelo portal: US$ 0,10 por mês.
   - Teste de disponibilidade **Standard** `zonari-health` no Application Insights `appi-zonari`: `/api/health` na URL do Web App, a cada **5 minutos**, **5 locais**, espera HTTP **200**, com novas tentativas. Resultado em 13/11/2026: 100%, 60 execuções bem-sucedidas, 0 falhas. Ele cria a regra `zonari-health-appi-zonari` (dispara com 2 ou mais locais com falha), ligada ao `ag-zonari`. Cobrado por execução: US$ 0,0005 por execução (API de preços do Azure, consulta em 13/11/2026; ver seção 6).

## 3. GitHub [DONO]

1. **Configurações > Environments > New environment**: nome `producao`.
2. **Antes de baixar o perfil de publicação** (Azure): ligar **Autenticação básica de publicação do SCM** no Web App. Ela vem desligada por padrão.
3. **Configurações > Secrets and variables > Actions > Secrets**: criar `AZURE_WEBAPP_PUBLISH_PROFILE`. O valor é o XML do perfil de publicação, baixado em **Web App > Visão geral > Baixar perfil de publicação** (depois do passo 2 do GitHub, ou seja, com a autenticação básica já ligada). Apagar o arquivo baixado depois de colar.
4. **Configurações > Secrets and variables > Actions > Variables**: criar
   - `AZURE_WEBAPP_NAME` = nome do Web App (`zonari-gs`, sem o domínio);
   - `ZONARI_DEPLOY_ATIVO` = `true`.

   Kill switch: com `false`, o job de deploy é pulado. A imagem continua sendo construída e publicada no GHCR.
5. **Pacotes > zonari > Configurações do pacote > Alterar visibilidade > Público**. Só é possível depois do primeiro build (passo 4.1), porque o pacote é criado nele. O Web App puxa a imagem sem credenciais, então o pacote precisa estar público antes do primeiro deploy.
6. Conferir o que foi cadastrado (só nomes aparecem, nunca valores):

   ```
   gh secret list
   gh secret list --env producao
   gh variable list
   ```

## 4. Primeiro deploy

1. **[CI]** Push em `feat/mvp` dispara o workflow `MVP Zonari`. Ele roda os jobs `testes` e `imagem`. O job `deploy` não roda nessa branch.
2. **[DONO]** Em **Actions**, conferir que o run está verde. Depois, tornar o pacote `zonari` público (passo 3.5).
3. **[DONO]** Abrir PR de `feat/mvp` para `main` e fazer o merge.
4. **[CI]** O push em `main` roda `testes` > `imagem` > `deploy` (se `ZONARI_DEPLOY_ATIVO` for `true`) > health check. Vale para todo commit na `main`, não só para o primeiro: é o deploy a cada commit (decisão `docs/engineering/decisions/2026-11-13-deploy-a-cada-commit-main.md`). O health check usa a URL que o próprio deploy devolve (`steps.deploy.outputs.webapp-url`), porque o domínio pode ter sufixo; tenta `/api/health` com até 10 novas tentativas, 15 segundos entre elas.
5. **[DONO] Verificação:**
   - Actions: os jobs `Testes (backend e frontend)`, `Imagem Docker (GHCR)` e `Deploy (Azure App Service)` em verde, e o passo "Health check em produção" com sucesso.
   - No navegador ou no terminal: `curl <URL-do-Web-App>/api/health` deve responder `{"status":"ok"}` com HTTP 200. A URL é a da **Visão geral** do Web App (no MVP: https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net).
   - Em Web App > **Fluxo de log** (Log stream), a linha `Application startup complete` indica que o app subiu.

Se o health check falhar, olhar o Fluxo de log. Duas causas comuns, já tratadas pelo código com erro explícito na inicialização:

- `DATABASE_URL` ausente em produção: `RuntimeError` ao importar a app.
- `JWT_SECRET` com menos de 32 caracteres: `RuntimeError` ao importar a app.

O pooler de transação do Supabase (porta 6543) não aceita statements preparados do psycopg 3; por isso `compartilhado/db.py` cria o engine Postgres com `prepare_threshold=None`. Se mesmo assim aparecer `prepared statement ... does not exist` nos logs, use a connection string do **Session pooler** (porta 5432).

## 5. Primeiro operador [DONO]

O papel padrão de quem se cadastra é `morador`. Para ter um operador:

1. Criar a conta pelo app, com o e-mail que será operador.
2. No SQL Editor do Supabase, no projeto `zonari`:

   ```sql
   update zonari.usuarios set papel = 'operador' where email = '<email>';
   ```

A mudança vale na hora (conferido em 11/11/2026).

## 6. Custo e evidências para a disciplina

Custo estimado: plano e regras de alerta pelo portal Azure (11/11/2026 e 13/11/2026); teste de disponibilidade pela API de preços do Azure (13/11/2026).

| Item | Custo |
| --- | --- |
| App Service plan B1 Linux (East US) | US$ 12,41 por mês |
| Teste de disponibilidade Standard `zonari-health` (estimativa: 5 locais, a cada 5 min, 43.200 execuções por mês a US$ 0,0005) | US$ 21,60 por mês |
| Regras de alerta `alerta-5xx-zonari` e `zonari-health-appi-zonari` (US$ 0,10 cada) | US$ 0,20 por mês |
| Application Insights | nível gratuito até 5 GB por mês |
| GHCR (pacote público) | gratuito |
| Supabase (plano free) | gratuito |
| GitHub Actions (repositório público) | gratuito |
| Total | cerca de US$ 34,21 por mês |

Um App Service parado continua cobrando. Ao terminar a correção ou a entrega, apagar o Resource Group `rg-zonari` (ele contém o plano, o Web App e o Application Insights).

O que entra no PDF da disciplina de DevOps (prints sem segredos visíveis: mascarar `DATABASE_URL` e `JWT_SECRET`):

- Diagrama da arquitetura (seção 3 do `README.md`).
- Actions com os jobs verdes e o health check.
- Pacote GHCR público.
- Web App em execução, com HTTPS Only, Always On e health check configurados.
- `/api/health` respondendo 200 na URL pública.
- Application Insights recebendo requisições e as regras de alerta e o teste de disponibilidade (seção 2.8).
- Estimativa de custo (tabela acima).
- Links clicáveis: URL do MVP e repositório. Ficha Técnica abrindo o `README.md`.
