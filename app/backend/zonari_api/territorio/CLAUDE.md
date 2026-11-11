# territorio (hexágonos H3, score e nível)

Calcula o score (0..1) e o nível (`baixo` < 0,5 <= `moderado` < 0,9 <= `elevado`) de cada hexágono res 9 e carrega a semente `seed/hexagonos.csv`.

## Onde está
- `dominio.py`: `score`, `nivel`, `validar_h3` (regex 15 hex minúsculos), `linha_semente`. Pura.
- `aplicacao.py`: `score_de` (porta para moradia), `carregar_semente` (upsert por h3, chamado no lifespan de `main.py`), `listar`, `detalhe`.
- `infra.py`: modelo `Hexagono` (tabela `hexagonos`).
- `api.py`: `GET /api/hexagonos` e `GET /api/hexagonos/{h3}` (públicas; token opcional só para `meu`/`ja_confirmei`).

## O que quebra se mexer errado
- Score = `min(1, score_base + 0,08 * confirmados)`, arredondado em 4 casas. `confirmados` vem de `atencao.aplicacao.confirmados_ativos_por_h3`; não contar pontos aqui.
- `nivel_atencao` do CSV é ignorado (não é lido nem gravado). O nível sai sempre do score.
- `listar` inclui hexágono da semente com score > 0 e hexágono sem semente que só tem pontos confirmados.
- `detalhe` responde 404 se o h3 não está na semente e não tem pontos ativos; 422 se o h3 é malformado.
- Carga da semente é upsert: rodar de novo não duplica nem zera nada.

## Onde ir pra mais
- Contrato dos endpoints e portas entre contextos: `app/CONTRATO.md`.
- Contagem de pontos: `zonari_api/atencao/`.
