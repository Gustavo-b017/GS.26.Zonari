# Deploy do MVP Zonari (Supabase, Azure App Service, GitHub Actions)

Passo a passo para publicar o MVP e deixá-lo com URL pública, HTTPS, deploy automático e alerta. Cada passo indica quem executa:

- **[DONO]**: ação manual no portal (Supabase, Azure, GitHub).
- **[CI]**: executado pelo workflow `.github/workflows/mvp.yml`.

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

1. **Resource group**: criar (ex.: `rg-zonari`) numa região de sua escolha.
2. **App Service plan**: Linux, tier **B1**.
3. **Web App**: publicar como **Container**, sistema **Linux**, no plano acima. Em Container, imagem de registro externo: `ghcr.io/gustavo-b017/zonari:latest`. Sem credenciais, porque o pacote será público (passo 3.4).
4. Na criação, em Monitoring, criar um **Application Insights** na mesma região do Web App.
5. **Configuration > Application settings**: adicionar as variáveis abaixo e salvar (salvar reinicia o app).

   | Nome | Valor |
   | --- | --- |
   | `DATABASE_URL` | connection string do passo 1 |
   | `JWT_SECRET` | segredo com 32 caracteres ou mais, gerado com o comando abaixo |
   | `ZONARI_AMBIENTE` | `producao` |
   | `WEBSITES_PORT` | `8000` (porta em que o container escuta) |
   | `APPLICATIONINSIGHTS_CONNECTION_STRING` | connection string do Application Insights (página Overview do recurso) |

   Gerar o `JWT_SECRET` (no seu computador):

   ```
   python -c "import secrets;print(secrets.token_urlsafe(48))"
   ```

   Trocar o `JWT_SECRET` depois invalida todos os logins. Não é preciso configurar a Visão: o `Dockerfile` já define `VISAO_PATH` e `TESSDATA_PREFIX`.
6. **Configuration > General settings**: **HTTPS Only** = On e **Always On** = On.
7. **Monitoring > Health check**: habilitar, com o caminho `/api/health`.
8. **Monitoring > Alerts > Create alert rule**, com o Web App como recurso:
   - Sinal: métrica **Http 5xx** do App Service, agregação Total, limite **maior que 5**, janela de **5 minutos**.
   - Action group com e-mail da equipe.
   - Opcional: teste de disponibilidade do Application Insights apontando para `https://<app>.azurewebsites.net/api/health`.

## 3. GitHub [DONO]

1. **Settings > Environments > New environment**: nome `producao`.
2. **Settings > Secrets and variables > Actions > Secrets**: criar `AZURE_WEBAPP_PUBLISH_PROFILE`. O valor é o XML do publish profile, baixado em **Web App > Overview > Download publish profile**. Apagar o arquivo baixado depois de colar.
3. **Settings > Secrets and variables > Actions > Variables**: criar
   - `AZURE_WEBAPP_NAME` = nome do Web App (sem `.azurewebsites.net`);
   - `ZONARI_DEPLOY_ATIVO` = `true`.

   Kill switch: com `false`, o job de deploy é pulado. A imagem continua sendo construída e publicada no GHCR.
4. **Packages > zonari > Package settings > Change visibility > Public**. Só é possível depois do primeiro build (passo 4.1), porque o pacote é criado nele.
5. Conferir o que foi cadastrado (só nomes aparecem, nunca valores):

   ```
   gh secret list
   gh secret list --env producao
   gh variable list
   ```

## 4. Primeiro deploy

1. **[CI]** Push em `feat/mvp` dispara o workflow `MVP Zonari`. Ele roda os jobs `testes` e `imagem`. O job `deploy` não roda nessa branch.
2. **[DONO]** Em **Actions**, conferir que o run está verde. Depois, tornar o pacote `zonari` público (passo 3.4).
3. **[DONO]** Abrir PR de `feat/mvp` para `main` e fazer o merge.
4. **[CI]** O push em `main` roda `testes` > `imagem` > `deploy` (se `ZONARI_DEPLOY_ATIVO` for `true`) > health check, que tenta `/api/health` por até 10 vezes, com 15 segundos entre tentativas.
5. **[DONO] Verificação:**
   - Actions: os jobs `Testes (backend e frontend)`, `Imagem Docker (GHCR)` e `Deploy (Azure App Service)` em verde, e o passo "Health check em produção" com sucesso.
   - No navegador ou no terminal: `curl https://<AZURE_WEBAPP_NAME>.azurewebsites.net/api/health` deve responder `{"status":"ok"}` com HTTP 200.
   - Em Web App > Log stream, a linha `Application startup complete` indica que o app subiu.

Se o health check falhar, olhar o Log stream. Duas causas comuns, já tratadas pelo código com erro explícito na inicialização:

- `DATABASE_URL` ausente em produção: `RuntimeError` ao importar a app.
- `JWT_SECRET` com menos de 32 caracteres: `RuntimeError` ao importar a app.

O pooler de transação do Supabase (porta 6543) não aceita statements preparados do psycopg 3; por isso `compartilhado/db.py` cria o engine Postgres com `prepare_threshold=None`. Se mesmo assim aparecer `prepared statement ... does not exist` nos logs, use a connection string do **Session pooler** (porta 5432).

## 5. Custo e evidências para a disciplina

Estimativa mensal (conferir na Azure Pricing Calculator antes de entregar):

| Item | Custo |
| --- | --- |
| App Service plan B1 Linux | cerca de US$ 13 |
| Application Insights | nível gratuito até 5 GB por mês |
| GHCR (pacote público) | gratuito |
| Supabase (plano free) | gratuito |
| GitHub Actions (repositório público) | gratuito |
| Total | cerca de US$ 13 por mês |

O que entra no PDF da disciplina de DevOps (prints sem segredos visíveis: mascarar `DATABASE_URL` e `JWT_SECRET`):

- Diagrama da arquitetura (seção 3 do `README.md`).
- Actions com os jobs verdes e o health check.
- Pacote GHCR público.
- Web App em execução, com HTTPS Only, Always On e health check configurados.
- `/api/health` respondendo 200 na URL pública.
- Application Insights recebendo requisições e a regra de alerta criada.
- Estimativa de custo (tabela acima).
- Links clicáveis: URL do MVP e repositório. Ficha Técnica abrindo o `README.md`.
