# Deploy: GitHub Actions → GHCR → Azure App Service B1

[DECIDIDO 2026-11-11]

**Contexto.** O MVP sobe como uma imagem Docker única. O deploy precisa ser revisável e poder ser desligado sem mexer no código.

**Decisão.**
- Pipeline do GitHub Actions: testes (backend e frontend), imagem publicada no GHCR, deploy no Azure App Service no plano B1.
- O job de deploy só roda em push na `main` com `vars.ZONARI_DEPLOY_ATIVO == 'true'` (kill switch). Enquanto a variável não for `true`, o deploy não roda.
- Health check em produção ao final do deploy (`/api/health`), na URL devolvida pelo próprio deploy.
- Região: Web App, App Service plan e Application Insights em **East US**. O Resource Group `rg-zonari` pode ficar em outra região permitida.

**Motivo da região.** A assinatura de estudante da FIAP tem política de regiões permitidas (southcentralus, northcentralus, eastus, southafricanorth, mexicocentral). Brazil South é bloqueado, então East US foi a escolha.

**Consequência e estado.** No ar em https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net, desde o merge do PR #5 (deploy automático verde, run 43041602941). O domínio tem sufixo porque "Proteger o nome de host padrão exclusivo" está ligado; por isso o health check não monta a URL a partir do nome do app. Passos de criação e segredos: `app/DEPLOY.md`.

**Onde está no código.**
- `.github/workflows/mvp.yml:91`: condição do kill switch.
- `.github/workflows/mvp.yml:101` (`azure/webapps-deploy`), `:103` (`vars.AZURE_WEBAPP_NAME`), `:104` (`secrets.AZURE_WEBAPP_PUBLISH_PROFILE`), `:107` (health check), `:111` (curl em `webapp-url` + `/api/health`).
- `app/Dockerfile:24` (Tesseract) e `:45` (uvicorn com proxy headers).
- Monitoramento criado em 13/11/2026: grupo de ações `ag-zonari` (e-mail), teste de disponibilidade `zonari-health` em `/api/health` e regra `alerta-5xx-zonari` (Http5xx > 5 em 5 min); ver `app/DEPLOY.md` seção 2.8.
