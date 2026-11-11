# Recursos do Azure e segredos do deploy

Status: aberto · levantado em 2026-11-11

**O que é.**
- O workflow de deploy espera `vars.AZURE_WEBAPP_NAME`, `secrets.AZURE_WEBAPP_PUBLISH_PROFILE` e `vars.ZONARI_DEPLOY_ATIVO` (`.github/workflows/mvp.yml:91,102,103`).
- Em produção, o app exige `DATABASE_URL` e `JWT_SECRET` (>= 32 caracteres) (`app/backend/zonari_api/compartilhado/config.py`; `app/CONTRATO.md:67-68`).
- O roteiro passo a passo está em `app/DEPLOY.md` (arquivo ainda não commitado no momento do levantamento).

**Por que importa.** Sem os recursos e segredos, o job de deploy não publica, e o kill switch fica desligado.

**Em jogo.** Plano do App Service (B1, decisão em `docs/engineering/decisions/2026-11-11-deploy-ghcr-app-service-b1.md`) e onde ficam os segredos.

**Caminho provável.** Seguir `app/DEPLOY.md`: criar o Web App, cadastrar os App Settings e os segredos, rodar o workflow e só então ligar `ZONARI_DEPLOY_ATIVO`.

**Como fechar.** Executar `app/DEPLOY.md` na conta do dono, na ordem dele, e confirmar `curl https://<AZURE_WEBAPP_NAME>.azurewebsites.net/api/health` → `{"status":"ok"}`.

**Dono.** Dono do produto (conta Azure e repositório).
