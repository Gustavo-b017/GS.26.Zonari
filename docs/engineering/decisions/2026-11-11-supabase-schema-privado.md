# Banco do MVP no Supabase, em schema privado

[DECIDIDO 2026-11-11]

**Contexto.** O backend usa Postgres só como banco (`DATABASE_URL`) e cria as tabelas no startup com `Base.metadata.create_all`, sem RLS. O Supabase expõe o schema `public` pela Data API com a chave pública (publishable/anon), que é feita para circular: tabelas ali sem RLS ficariam legíveis por qualquer um (nome, e-mail, localização da casa).

**Decisão.**
- Projeto `zonari` (ref `iojjqbrrftkdqtymdhaz`), organização FIAP, plano free, região `sa-east-1`, criado pelo conector em 11/11/2026 (pendência `supabase-projeto` fechada).
- Tabelas do app no schema **`zonari`**, que a Data API não expõe. Migration `schema_zonari_privado`: `create schema zonari`; `revoke` de `public`, `anon` e `authenticated` no schema e nos privilégios padrão; `alter role postgres set search_path = zonari, public` (o `create_all` sem schema explícito cria tudo em `zonari`).
- O backend FastAPI é o único cliente do banco; não usar a Data API do Supabase nem mover tabelas para `public`.

**Consequência.**
- Nenhuma mudança de código: o schema vem do `search_path` do papel `postgres`.
- A senha do banco não foi exibida na criação: o dono redefine em Project Settings > Database e monta a `DATABASE_URL` (`app/DEPLOY.md`, seção 1).
- Projeto free pausa quando inativo: abrir o painel antes da correção.
