# ia (aviso por hexágono e chat de dúvidas)

Adaptador do pacote `zonari_ia` (`Entregaveis/IA.Generativa`) para o app. Duas rotas, ambas só para morador logado (`usuario_atual`): `GET /api/ia/avisos/{h3}` e `POST /api/ia/chat`. Contrato: `app/CONTRATO.md`. Regras do pacote (anonimização, moderação, fallback): `Entregaveis/IA.Generativa/CLAUDE.md`.

## Onde está
- `dominio.py`: puro. Pontos ativos -> relatos do pacote (id `p<id>`, texto "Tipo: descrição", no máximo 20, mais novos), BOs 12 m -> média mensal (`bos_para_ia`, mínimo 1 se houve BO), `sem_dados`, `assinatura` (ids dos pontos), `cache_vale` (TTL 24 h), `validar_pergunta` (1 a 500).
- `infra.py`: único lugar que importa `zonari_ia` (lazy; caminho `ZONARI_IA_PATH`, `append` no `sys.path`). `configuracao()` devolve None sem `OPENROUTER_API_KEY`. `gerar_aviso`, `responder`, `ChaveRecusada` (`LLMAuthErro`). Tabela `AvisoHexagono` (`aviso_hexagono`) e `aviso_obter`/`aviso_gravar` (upsert).
- `aplicacao.py`: `aviso_do_hexagono` (dados via `territorio.aplicacao.detalhe`), `perguntar`, `IAIndisponivel`.
- `api.py`: rotas, DTOs, limites (aviso 60/h, chat 20/15 min por usuário).
- Testes: `app/backend/tests/ia/` (LLM mockado em `requests.post`).

## O que quebra se mexer errado
- Fluxo do aviso: cache válido -> devolve; `sem_dados` -> não chama o modelo; sem chave -> 503; senão gera. `estado` = `publicado` só se `ResultadoAviso.publicavel`; não publicável ou fallback -> `indisponivel` com `aviso` null. Só `origem == "modelo"` e `publicavel` é gravado (fallback e não publicável são refeitos na próxima abertura).
- Invalidação: `assinatura` = ids dos pontos ativos do hexágono. Relato novo (ou expirado/oculto) muda a assinatura e refaz; confirmação de ponto não. TTL 24 h.
- Cache é persistido: tabela `aviso_hexagono` (h3 PK, `assinatura` JSON, `aviso` JSON, `modelo`, `gerado_em` UTC naive), uma linha por hexágono, criada pelo `create_all` (importada em `main.py`). Sobrevive a reinício e vale entre instâncias. Leitura e gravação usam sessões curtas (a gravação abre `Session` no mesmo bind após o LLM). Corrida: dois pedidos podem gerar juntos; `aviso_gravar` faz `merge` e, em `IntegrityError`, refaz como UPDATE (vale o último, sem lock). Colunas `JSON` funcionam em SQLite e Postgres. Mudar o formato do aviso exige tratar linhas antigas (sem migrations).
- Os BOs do app são de 12 meses e o prompt do pacote diz "30 dias": vai a média mensal. Mudar isso exige ajustar `schemas.BOs`/prompt do pacote.
- `aplicacao` chama `db.close()` antes de esperar o LLM, para não prender conexão do pool. Não usar `db` depois.
- Chave só por env, nunca logada. Chave ausente ou recusada (401/403) = 503 com a mesma mensagem. Timeout 20 s/tentativa e backoff (1, 2) fixados em `infra.py` (`ponytail:` pior caso ~3 min, abaixo dos 230 s do Azure).
- Chat é sem histórico entre chamadas (cada `Bot` nasce novo; a base é carregada uma vez com `lru_cache`).
- Testes nunca podem ler o `.env` do pacote: o `conftest` de `tests/ia` neutraliza `config.carregar_env` e apaga a chave do ambiente.
- Container: a imagem copia `zonari_ia/` e `base_conhecimento/` para `/app/ia` (`app/Dockerfile`, `.dockerignore`).
