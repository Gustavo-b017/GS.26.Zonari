# backend (FastAPI, DDD por contexto)

API do MVP Zonari. Entrada: `zonari_api/main.py` (`app`). Serve também o build do front (`FRONTEND_DIST`) com fallback SPA. Contrato completo: `app/CONTRATO.md`.

## Rodar e testar

- Venv: `.venv/` (Python 3.11). Instalar: `.venv/Scripts/python -m pip install -r requirements.txt`.
- Dev completo (API + front, Windows/Linux/macOS): `node app/dev.mjs` na raiz do repo (define `ZONARI_AMBIENTE=dev` e `JWT_SECRET` de dev). Lê `app/backend/.env` (`DATABASE_URL`, copiar de `.env.example`) com precedência ambiente > .env > padrões; com `DATABASE_URL` postgres liga o Supabase, que é o **mesmo banco da produção**. Sem o arquivo, SQLite.
- Dev só API: `ZONARI_AMBIENTE=dev .venv/Scripts/python -m uvicorn zonari_api.main:app --reload` (PowerShell: `$env:ZONARI_AMBIENTE="dev"`). Cria `zonari.db` aqui (gitignored).
- Testes: `.venv/Scripts/python -m pytest -q` → 220 passed (o teste de OCR real é pulado sem Tesseract). `tests/conftest.py` define `ZONARI_AMBIENTE=teste` e `DATABASE_URL=sqlite://` antes de importar a app; `limite` é limpo a cada teste.

## Configuração (env, `compartilhado/config.py`)

- `ZONARI_AMBIENTE`: só `dev` e `teste` liberam modo local. Ausente ou outro valor = **produção** (fail-closed).
- Produção: `DATABASE_URL` obrigatório e `JWT_SECRET` com >= 32 caracteres; senão `RuntimeError` no import.
- Dev/teste: `DATABASE_URL` padrão `sqlite:///./zonari.db`; `JWT_SECRET` vazio gera segredo aleatório (tokens invalidam ao reiniciar) e loga aviso.
- `APPLICATIONINSIGHTS_CONNECTION_STRING` (opcional): liga telemetria Azure Monitor via `compartilhado/observabilidade.py` (`ativar()` no `main.py`); sem ela é no-op.
- `OPENROUTER_API_KEY` (opcional, só por env; nunca logada): liga a IA (`/api/ia/*`). Sem ela, 503. `ZONARI_IA_PATH` (padrão `Entregaveis/IA.Generativa`; na imagem `/app/ia`). Demais variáveis do `zonari_ia` (`ZONARI_LLM_MODELOS`, `ZONARI_LLM_TEMPERATURA`...) valem; timeout e backoff são fixados em `ia/infra.py` (20 s, 1 s/2 s).
- Demais: `JWT_EXPIRA_H` (24); `FRONTEND_DIST` (padrão `app/frontend/dist`; sem a pasta, não há fallback SPA); `VISAO_PATH` (padrão `Entregaveis/Visão.Computacional`; OCR exige Tesseract); `SEED_HEXAGONOS` (padrão `seed/hexagonos.csv`).

## Estrutura (`zonari_api/`)

- `main.py`: composição. Importa os modelos de todos os contextos, inclui os 7 routers, middleware de corpo e headers, handler 422, `GET /api/health` e fallback SPA. Lifespan: `Base.metadata.create_all` (não há migrations) e carga da semente via `territorio.aplicacao.carregar_semente`.
- `compartilhado/` (não importa contexto): `config.py`, `db.py` (Base, engine, `get_db`, `agora()`), `seguranca.py` (bcrypt, JWT, `Principal`, `ler_token`, `usuario_atual`, `exigir_operador`), `geo.py` (H3 res 9), `limite.py` (limitador em memória).
- Contextos, cada um com as 4 camadas `dominio.py` (puro) · `aplicacao.py` (casos de uso, recebe `Session`) · `infra.py` (modelos, repositório, adaptadores) · `api.py` (rotas e DTOs; só traduz HTTP):

| Contexto | Rotas | Detalhe |
|---|---|---|
| identidade | `/api/auth/registrar`, `/api/auth/login`, `/api/me` (GET, DELETE = exclusão LGPD com senha; `aplicacao.excluir_conta` orquestra as portas `anonimizar/eliminar_do_usuario` dos outros contextos numa transação) | sem CLAUDE próprio; ver `app/CONTRATO.md` |
| territorio | `/api/hexagonos`, `/api/hexagonos/{h3}` (públicas) | `zonari_api/territorio/CLAUDE.md` |
| atencao | `/api/pontos` (GET público; POST, confirmar, ocultar) | `zonari_api/atencao/CLAUDE.md` |
| moradia | `/api/casa` (ocr, confirmar, manual, GET, DELETE) | `zonari_api/moradia/CLAUDE.md` |
| circulo | `/api/circulo` (convite, entrar, GET, DELETE) | `zonari_api/circulo/CLAUDE.md` |
| localizacao | `/api/localizacao` (compartilhamento GET/PUT, posicao PUT, membros GET) | `zonari_api/localizacao/CLAUDE.md` |
| ia | `/api/ia/avisos/{h3}`, `/api/ia/chat` (logado) | `zonari_api/ia/CLAUDE.md` |

## Regras de dependência

- `dominio` não importa `infra` nem `api`.
- `api` não consulta o banco: recebe `Session` via `Depends(get_db)` só para repassar à `aplicacao`.
- Um contexto não importa `infra` de outro. FK entre contextos é string (`ForeignKey("usuarios.id")`). Para ler dado de outro contexto, chama a `aplicacao` dele (import dentro da função quando há ciclo).
- `compartilhado` não importa contexto.
- Arquivo até 300 linhas; contexto que crescer vira pasta com as mesmas camadas.

## Segurança

- Auth: `usuario_atual` decodifica o JWT (HS256, exige `exp`/`sub`/`iat`) e lê o **papel do banco a cada requisição**. Rebaixamento vale na hora; usuário apagado = 401. `exigir_operador` = 403 se não for `operador`. O papel do token nunca decide permissão.
- Token opcional (`GET /api/pontos`, `GET /api/hexagonos/{h3}`): `_usuario_opcional` usa só `ler_token`, sem consultar o banco. Ausente ou inválido = anônimo. Consequência: token de usuário apagado ainda marca `meu`/`ja_confirmei` (não dá acesso a nada).
- Middleware `_limite_corpo_e_headers` (`main.py`): `Content-Length` não numérico ou > 11 MB → 413, antes de ler o corpo; qualquer POST/PUT/PATCH sem `Content-Length` (ex.: chunked) → 411. Toda resposta recebe HSTS, `nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy` (geolocation e camera só `self`) e CSP.
- Docs (`/docs`, `/redoc`, `/openapi.json`) desligados quando `PRODUCAO`.
- Limite de taxa (`compartilhado/limite.py`, `checar(chave, maximo, janela_s)`, janela deslizante, 429 com `Retry-After`):
  - `identidade`: registro 5/h por IP; login 10/15 min por IP (toda tentativa) e 5 **falhas**/15 min por par e-mail+IP (`checar(..., contar=False)` antes, `registrar` após 401), para ninguém travar a conta alheia de outro IP.
  - O IP vem de `request.client.host`: correto só com o uvicorn subindo com `--proxy-headers --forwarded-allow-ips=*` (ver seção Deploy de `app/CONTRATO.md`).
  - `circulo`: `entrar` 10/15 min por usuário.
  - `localizacao`: `PUT /posicao` 20/min por usuário.
  - `ia`: aviso 60/h e chat 20/15 min por usuário.
  - Chaves vencidas são varridas (a cada 60 s) e há teto de 50 mil chaves, para o dicionário não crescer sem limite.
  - `ponytail:` estado em memória do processo. Com várias instâncias o limite fica por instância; trocar por Redis ou limite no gateway do Azure.
- Erros: `{"detail": "<mensagem PT-BR>"}`. O handler 422 devolve só o primeiro erro de validação.

## Não óbvio

- Datas UTC naive (`agora()`): o SQLite devolve datetime sem fuso. Saída sempre com fuso: campos datetime dos DTOs usam `DataUTC` (`compartilhado/tempo.py`); `atencao/aplicacao._dict` usa `iso_utc` porque o hexágono devolve pontos sem DTO.
- Bcrypt: senha com mais de 72 bytes é recusada em `identidade/dominio.py` (`SENHA_MAX_BYTES`).
- `identidade.aplicacao.tem_casa` delega a `moradia.aplicacao.tem_casa` (import dentro da função). Testes que stubam `zonari_api.moradia.aplicacao` em `sys.modules` precisam fornecer `tem_casa` também.
- Carga da semente é upsert idempotente, mas lê a tabela inteira (`ponytail:` em `territorio/aplicacao.py`).
- Membro do círculo é vínculo mútuo: o caso de uso grava as duas linhas de `MembroCirculo`.
