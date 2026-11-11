# Arquitetura do MVP

[DECIDIDO 2026-11-11]

**Contexto.** O MVP precisa subir como uma entrega única e simples, com banco gerenciado e autenticação própria.

**Decisão.**
- Um container no Azure App Service: FastAPI (`app/backend`) serve a API em `/api/*` e o build do React (`app/frontend/dist`) em `/`.
- Front: React + Vite + TypeScript, mobile-first (alvo 360x640, funciona em 320 px), MapLibre GL + h3-js, mapa base CARTO Positron (sem chave).
- Banco: Postgres do Supabase, só como banco, via `DATABASE_URL`. Dev e testes usam SQLite pela mesma URL.
- Auth própria: JWT HS256 com `JWT_SECRET` por env; senha com bcrypt. Papéis: `morador` (padrão) e `operador` (modera pontos).
- Visão: o backend importa `pipeline` e `geo` de `Entregaveis/Visão.Computacional` (via `VISAO_PATH`), sem copiar código.
- H3 resolução 9, São Paulo. Vocabulário: "atenção", nunca "perigo".

**Onde está no código.**
- `app/backend/zonari_api/main.py`: API, handler de SPA e carga da semente no lifespan.
- `app/backend/zonari_api/compartilhado/config.py`: `DATABASE_URL`, `JWT_SECRET` (produção exige >= 32 caracteres).
- `app/Dockerfile:45`: `uvicorn zonari_api.main:app` com `--proxy-headers --forwarded-allow-ips=*`.
- Detalhe completo: `app/CONTRATO.md` (seção Arquitetura) e `app/backend/CLAUDE.md`.
