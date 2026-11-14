# 1. Resumo da entrega

O Zonari é um sistema de segurança comunitária por bairro: cruza boletins de ocorrência da SSP-SP com relatos de moradores, em hexágonos H3, para mostrar onde a atenção é necessária. O MVP está em produção desde 11/11/2026 no Azure App Service (East US), em um único contêiner Docker com a API FastAPI e o front React, e usa um banco Postgres no Supabase.

[URL pública do MVP: zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net](https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net)

[Repositório público: github.com/Gustavo-b017/GS.26.Zonari](https://github.com/Gustavo-b017/GS.26.Zonari)

[Ficha Técnica do MVP (abre o README)](https://github.com/Gustavo-b017/GS.26.Zonari/blob/main/README.md)

| Critério | Pontos | O que foi entregue | Seção |
|---|---|---|---|
| Deploy | 3,5 | MVP em URL pública com HTTPS Only, Always On e health check em /api/health | 3 e 4 |
| CI/CD | 3,0 | Workflow do GitHub Actions com 3 jobs encadeados (testes, imagem no GHCR, deploy), a cada push na main | 5 |
| Segurança | 3,0 | Segredos fora do código (GitHub Secrets e App Settings), falha na subida sem segredo válido, acesso por papel (morador e operador) | 6 |
| Monitoramento | 3,0 | Application Insights, teste de disponibilidade a cada 5 minutos em 5 regiões e duas regras de alerta que avisam o responsável por e-mail | 7 |
| Custo e documentação | 1,5 | Estimativa de custo (cerca de US$ 34,21 por mês, com o teste de disponibilidade), diagrama, README com Ficha Técnica e DEPLOY.md | 2, 8 e 9 |

# 2. Arquitetura

O cidadão acessa o app pelo navegador, sempre por HTTPS. Um único contêiner no App Service serve a API em /api/* e o build do React em /. A imagem é construída pelo GitHub Actions e publicada no GitHub Container Registry (GHCR), que é público; o App Service puxa a imagem de lá, sem credenciais. O banco é o Postgres do Supabase, acessado por DATABASE_URL. O Application Insights recebe a telemetria e as regras de alerta do Azure Monitor avisam o responsável por e-mail.

![Diagrama da arquitetura de produção](arquitetura.png)

![Fluxo de CI/CD: do push ao health check em produção](cicd.png)

# 3. Deploy

O Web App `zonari-gs` roda em um App Service plan Linux B1 (`plan-zonari`), no grupo de recursos `rg-zonari`, como contêiner único cuja imagem vem do GHCR (`ghcr.io/gustavo-b017/zonari`). A região é East US porque a assinatura de estudante da FIAP bloqueia Brazil South por política de regiões. A decisão (GHCR público e B1 com contêiner único) está registrada em `docs/engineering/decisions/2026-11-11-deploy-ghcr-app-service-b1.md`.

Na configuração do Web App: **Somente HTTPS** ligado, **Sempre ativado** ligado, FTP somente por FTPS e a verificação de integridade apontando para `/api/health`. A autenticação básica do SCM fica ligada porque o perfil de publicação usado pelo deploy depende dela.

![Visão geral do Web App zonari-gs: em execução em East US, plano B1 Linux, contêiner do GHCR e integridade 100%](../Prints/Azure.Visao.Geral.png)

![Configurações gerais do Web App: Sempre ativado e Somente HTTPS ligados, FTP somente por FTPS](../Prints/Azure.SCM.Sempre.Ativo.Https.png)

![Endpoint /api/health na URL pública, em HTTPS, respondendo {"status":"ok"}](../Prints/health.png)

![MVP no ar na URL pública: mapa de atenção de São Paulo em viewport de celular](../Prints/Site.Mapa.png)

![MVP no ar: detalhe do mapa de calor de atenção sobre o centro de São Paulo](../Prints/Site.Mapa.Detalhe.png)

# 4. Deploy automático a cada commit

Cada push na `main` dispara o workflow inteiro: testes (backend e frontend), imagem publicada no GHCR, deploy no Azure App Service e health check em `/api/health`, sem passo manual. A variável `ZONARI_DEPLOY_ATIVO` é o kill switch: com `false`, o job de deploy é pulado e a imagem continua sendo publicada. Verificado em 14/11/2026: `ZONARI_DEPLOY_ATIVO=true` no repositório e, nos 38 runs de push na `main` até o run 43634283301, 36 concluíram com sucesso, incluindo o deploy (nesse run, os três jobs verdes). Os 2 que falharam pararam no job de testes (uma guarda contra caminho absoluto de máquina e um teste intermitente de sorteio de códigos, já corrigido); neles a imagem e o deploy foram pulados, e a versão em produção não mudou. Depois do deploy, o health check confirma que o app responde (seção 5).

# 5. CI/CD com GitHub Actions

O workflow `.github/workflows/mvp.yml` roda em push para `main` e `feat/mvp`, em pull request para `main` e manualmente (`workflow_dispatch`), com três jobs encadeados por `needs`:

- **1. testes** (`Testes (backend e frontend)`): guarda que recusa caminho absoluto de máquina nos arquivos versionados, Python 3.11, `pytest` do backend e build do front com Node 24. Roda também em pull requests.
- **2. imagem** (`Imagem Docker (GHCR)`): só em push. Faz login no GHCR com o `GITHUB_TOKEN` e publica `ghcr.io/<dono>/zonari` com as tags `sha` do commit (rastreabilidade e rollback) e `latest`.
- **3. deploy** (`Deploy (Azure App Service)`): só em push na `main` e só se a variável `ZONARI_DEPLOY_ATIVO` for `true` (kill switch, seção 4). Usa o environment `producao` e a action `azure/webapps-deploy`, que troca a imagem do App Service pela do commit. Em seguida, o health check chama `/api/health` na URL devolvida pelo deploy, com até 10 novas tentativas e 15 segundos entre elas, e falha o job se o app não responder.

![Job de testes (backend e frontend) concluído com sucesso no run do merge da PR #5](../Prints/Github.Actions.Testes.png)

![Job de imagem Docker: build e push no GHCR concluídos](../Prints/Github.Actions.Docker.png)

![Job de deploy no Azure App Service, com o passo "Health check em produção" concluído](../Prints/Github.Actions.Deploy.png)

![Environment producao cadastrado no repositório](../Prints/Github.Environments.png)

![Pacote zonari no GHCR com visibilidade pública (o App Service puxa a imagem sem credenciais)](../Prints/Github.Packege.Public.png)

![Configurações do pacote: origem no repositório GS.26.Zonari e acesso do GitHub Actions](../Prints/Github.Packege.Settings.png)

# 6. Segurança

**Segredos fora do código.** Só arquivos `.env.example` (sem valores) estão versionados. Cada segredo vive só onde é usado:

| Segredo ou configuração | Onde vive | Quem usa |
|---|---|---|
| AZURE_WEBAPP_PUBLISH_PROFILE | GitHub Secrets (do repositório) | Job de deploy (azure/webapps-deploy) |
| AZURE_WEBAPP_NAME, ZONARI_DEPLOY_ATIVO | GitHub Variables (não sensíveis) | Job de deploy (nome do app e kill switch) |
| GITHUB_TOKEN | Gerado pelo GitHub a cada run | Job de imagem (push no GHCR) |
| DATABASE_URL | Azure App Settings | API (conexão com o Postgres do Supabase) |
| JWT_SECRET | Azure App Settings | API (assinatura dos tokens de login) |
| OPENROUTER_API_KEY | Azure App Settings (opcional; não aparece na captura abaixo) | API (resumo por IA e chat; sem ela as rotas /api/ia respondem 503) |
| APPLICATIONINSIGHTS_CONNECTION_STRING | Azure App Settings | Telemetria para o Application Insights |

**Falha ao subir sem segredo válido (fail-fast).** Em produção, o backend não inicia sem `DATABASE_URL` nem com `JWT_SECRET` fraco (menos de 32 caracteres): levanta erro explícito na inicialização, em vez de rodar de forma insegura.

**HTTPS Only.** Todo acesso HTTP é redirecionado para HTTPS (print da seção 3).

**Acesso por papel.** Cada usuário tem um papel, `morador` (padrão de quem se cadastra) ou `operador`, conferido no banco a cada requisição restrita (o token JWT só identifica o usuário). Rotas restritas, como ocultar um ponto de atenção, exigem o papel `operador` e respondem 403 para morador. O primeiro operador é promovido por SQL direto no banco, nunca pelo app.

**Decisão consciente: sem Key Vault.** No MVP, os segredos ficam em GitHub Secrets e Azure App Settings, sem nenhum valor no repositório, o que atende o prazo e o custo. O caminho de evolução é o Azure Key Vault com Key Vault references nas App Settings: o segredo sai da configuração do App Service e passa a ter controle de acesso e auditoria, sem mudar o código.

![Variáveis de ambiente do Web App no Azure: valores ocultos ("Exibir valor"), incluindo DATABASE_URL, JWT_SECRET e a connection string do Application Insights](../Prints/Azure.Variaveis.de.ambiente.png)

![GitHub Secrets: AZURE_WEBAPP_PUBLISH_PROFILE cadastrado, valor nunca exibido](../Prints/Github.Secrets.Actions.png)

![GitHub Variables: AZURE_WEBAPP_NAME e ZONARI_DEPLOY_ATIVO (valores não sensíveis)](../Prints/Github.Variables.Actions.png)

# 7. Monitoramento e alerta

O monitoramento foi configurado no portal Azure em 13/11/2026 e avisa o responsável antes de o cidadão reclamar:

| O que avisa | Quando dispara | Para quem |
|---|---|---|
| Regra `alerta-5xx-zonari` (métrica Http5xx do Web App `zonari-gs`) | Mais de 5 erros 5xx (total) em 5 minutos, avaliada a cada 1 minuto; severidade 2 (Aviso) | Grupo de ações `ag-zonari`: e-mail `email-equipe` |
| Regra `zonari-health-appi-zonari`, criada pelo teste de disponibilidade `zonari-health` | 2 ou mais locais com falha ao chamar `/api/health` | Grupo de ações `ag-zonari`: e-mail `email-equipe` |

**Telemetria.** O Application Insights `appi-zonari` (East US) está vinculado ao Web App e recebe requisições e logs. O App Service também faz health check em `/api/health`.

**Teste de disponibilidade Standard `zonari-health`.** Verifica `/api/health` a cada 5 minutos, a partir de 5 regiões (Brazil South, East Asia, North Central US, South Central US e West Europe), esperando HTTP 200, com novas tentativas. Resultado na captura (última hora): 100% de disponibilidade, 60 execuções bem-sucedidas e 0 falhas, compatível com 5 regiões × 12 execuções por hora.

**Grupo de ações `ag-zonari`** (`rg-zonari`, East US): notificação `email-equipe` por e-mail, com status Verificado.

![Application Insights do Web App: o app está conectado ao recurso appi-zonari](../Prints/Azure.Insights.v1.png)

![Application Insights: recurso existente appi-zonari, no grupo rg-zonari, em East US](../Prints/Azure.Insights.v2.png)

![Log de atividade do Web App no grupo rg-zonari: operações de criação, configuração e publicação](../Prints/Azure.Logs.png)

![Verificação de integridade do App Service ligada, com o caminho /api/health](../Prints/Azure.Monitoramento.png)

![Grupo de ações ag-zonari com a notificação por e-mail email-equipe, status Verificado](../Prints/Azure.Alerta.Grupo.Acoes.png)

![E-mail de verificação recebido ao cadastrar o endereço no grupo de ações ag-zonari (Azure Monitor)](../Prints/Azure.Alerta.Email.Teste.png)

![Teste de disponibilidade zonari-health: 100% na última hora, 60 execuções bem-sucedidas e 0 falhas, nas 5 regiões](../Prints/Azure.Disponibilidade.Teste.png)

![Regra alerta-5xx-zonari: Http5xx, Total, maior que 5, janela de 5 minutos, verificada a cada 1 minuto, severidade 2 - Aviso, ação ag-zonari](../Prints/Azure.Alerta.Regra.5xx.v2.png)

![Regras de alerta habilitadas: alerta-5xx-zonari (Http5xx > 5) e zonari-health-appi-zonari (localizações com falha >= 2)](../Prints/Azure.Alerta.Regras.png)

![Regra zonari-health-appi-zonari: escopo appi-zonari, ação ag-zonari e custo mensal estimado de US$ 0,10 exibido pelo portal](../Prints/Azure.Alerta.Regras.Health.png)

# 8. Estimativa de custo

Valores do portal Azure (11/11/2026 e 13/11/2026) e da API de preços do Azure (13/11/2026), região East US:

| Item | Custo |
|---|---|
| App Service plan B1 Linux (East US) | US$ 12,41 por mês |
| Teste de disponibilidade Standard `zonari-health` (estimativa: 5 locais, a cada 5 min, 43.200 execuções por mês a US$ 0,0005) | US$ 21,60 por mês |
| Regras de alerta `alerta-5xx-zonari` e `zonari-health-appi-zonari` (US$ 0,10 cada) | US$ 0,20 por mês |
| Application Insights | Nível gratuito até 5 GB por mês |
| GHCR (pacote público) | Gratuito |
| Supabase (plano free) | Gratuito |
| GitHub Actions (repositório público) | Gratuito |
| Total | Cerca de US$ 34,21 por mês |

**Fontes.** Preço do teste: API pública de preços do Azure (`prices.azure.com/api/retail/prices`, serviço Azure Monitor, meter "Standard Web Test Execution", eastus, US$ 0,0005 por execução), consultada em 13/11/2026; a página de preços do Azure Monitor não exibiu o valor. Custo do plano e das regras: portal Azure (11/11/2026 e 13/11/2026). A contagem (5 locais × 288 execuções por dia × 30 dias) é estimativa: a configuração (5 locais, a cada 5 min) veio do cadastro no portal e não foi relida do Azure em 13/11/2026 (az CLI não instalado na máquina de trabalho), mas as 60 execuções da última hora na captura (5 regiões × 12) são compatíveis com ela. Não verificado se há franquia gratuita de execuções.

**Encerramento de recursos.** Um App Service parado continua cobrando. Após a correção e a entrega, o grupo de recursos `rg-zonari` (plano, Web App, Application Insights, grupo de ações e regras de alerta) será apagado para encerrar a cobrança.

# 9. Links e encerramento

O passo a passo completo do deploy está em `app/DEPLOY.md` e a decisão de arquitetura em `docs/engineering/decisions/`. Links:

[URL pública do MVP](https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net)

[Health check do MVP (/api/health)](https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net/api/health)

[Repositório público (GitHub)](https://github.com/Gustavo-b017/GS.26.Zonari)

[Workflow do GitHub Actions (mvp.yml)](https://github.com/Gustavo-b017/GS.26.Zonari/blob/main/.github/workflows/mvp.yml)

[Ficha Técnica do MVP (README)](https://github.com/Gustavo-b017/GS.26.Zonari/blob/main/README.md)
