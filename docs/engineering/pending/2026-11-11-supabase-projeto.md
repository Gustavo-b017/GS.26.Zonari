# Projeto Supabase do MVP

Status: aberto · levantado em 2026-11-11

**O que é.**
- O banco de produção é Postgres do Supabase, só como banco, via `DATABASE_URL` (`app/CONTRATO.md:10`; `app/backend/zonari_api/compartilhado/config.py`). Não há código específico do Supabase em `app/backend/zonari_api` (busca sem ocorrência).
- O projeto `zonari` (free, sa-east-1) ainda não foi criado. O conector do Claude ficou desconectado após a troca de conta (informado na fatia).

**Por que importa.** Sem o banco, o deploy em produção não sobe: `app/backend/CLAUDE.md:14` exige `DATABASE_URL` em produção.

**Em jogo.** Nenhum: é criação de recurso. A conta correta precisa ser a do dono do projeto.

**Caminho provável.** Criar o projeto na conta do dono e guardar a connection string como variável do App Service.

**Como fechar.**
1. Criar o projeto `zonari` (free, sa-east-1) na conta do dono.
2. Cadastrar `DATABASE_URL` no App Service (ver `docs/engineering/pending/2026-11-11-azure-recursos-e-segredos.md`).
3. Subir o app e confirmar `GET /api/health` com o banco em uso (as tabelas são criadas no lifespan por `Base.metadata.create_all`, `app/backend/CLAUDE.md:21`).

**Dono.** Dono do produto (conta do Supabase).
