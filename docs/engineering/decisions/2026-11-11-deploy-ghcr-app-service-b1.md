# Deploy: GitHub Actions → GHCR → Azure App Service B1

[DECIDIDO 2026-11-11]

**Contexto.** O MVP sobe como uma imagem Docker única. O deploy precisa ser revisável e poder ser desligado sem mexer no código.

**Decisão.**
- Pipeline do GitHub Actions: testes (backend e frontend), imagem publicada no GHCR, deploy no Azure App Service no plano B1.
- O job de deploy só roda em push na `main` com `vars.ZONARI_DEPLOY_ATIVO == 'true'` (kill switch). Enquanto a variável não for `true`, o deploy não roda.
- Health check em produção ao final do deploy (`/api/health`).

**Onde está no código.**
- `.github/workflows/mvp.yml:91`: condição do kill switch.
- `.github/workflows/mvp.yml:100` (`azure/webapps-deploy`), `:102` (`vars.AZURE_WEBAPP_NAME`), `:103` (`secrets.AZURE_WEBAPP_PUBLISH_PROFILE`), `:107` (health check).
- `app/Dockerfile:24` (Tesseract) e `:45` (uvicorn com proxy headers).
- Recursos e segredos ainda não cadastrados: `docs/engineering/pending/2026-11-11-azure-recursos-e-segredos.md`.
