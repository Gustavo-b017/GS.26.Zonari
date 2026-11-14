# territorio (hexágonos H3, score e nível)

Calcula o score (0..1) e o nível (`baixo` < 0,5 <= `moderado` < 0,9 <= `elevado`) de cada hexágono res 9 e carrega a semente `seed/hexagonos.csv`.

## Onde está
- `dominio.py`: `score`, `nivel`, `validar_h3` (regex 15 hex minúsculos), `linha_semente`, `estimar_base`, `VIZINHOS_MINIMOS`. Pura.
- `aplicacao.py`: `score_de` (porta para moradia), `carregar_semente` (upsert por h3, chamado no lifespan de `main.py`), `listar`, `detalhe`.
- `infra.py`: modelo `Hexagono` (tabela `hexagonos`).
- `api.py`: `GET /api/hexagonos` e `GET /api/hexagonos/{h3}` (públicas; token opcional só para `meu`/`ja_confirmei`).

## O que quebra se mexer errado
- Score = `dominio.score(base, confirmados, com_morador)` = `min(1, base + 0,08 * (confirmados - com_morador) + 0,12 * com_morador)`, 4 casas. `(confirmados, com_morador)` vem de `atencao.aplicacao.confirmados_com_morador_por_h3`; não contar pontos aqui. Morador verificado (`dominio.morador_verificado`): casa `ocr_confirmado`/`ocr_corrigido` em `grid_disk(h3 do ponto, RAIO_MORADOR_K=1)`; `PESO_MORADOR=1,5`. `listar` e `score_de` usam a mesma porta.
- `nivel_atencao` do CSV é ignorado (não é lido nem gravado). O nível sai sempre do score.
- `listar` inclui hexágono da semente com score > 0, hexágono sem semente que só tem pontos confirmados e hexágono estimado.
- Estimativa (`estimado: true`): célula fora da semente com >= 3 vizinhos (`h3.grid_ring(h3, 1)`) da semente com `score_base > 0` usa a média deles como base; score final = `dominio.score(base_estimada, confirmados da própria célula)`. Estimativa nunca entra na média de outra (sem propagação); célula da semente nunca é estimada. `listar` calcula tudo em memória numa passada; `detalhe` consulta só o anel da célula. `score_de` (porta p/ moradia e círculo) também estima, para o nível bater com o mapa; `detalhe` o reutiliza.
- `detalhe` responde 200 para toda célula H3 res 9 válida (fora da semente, sem pontos e sem vizinhança suficiente vem vazio: score 0, `bos_12m` 0, `bairro` null, `pontos` []; score via `score_de`); 404 se a célula é inválida ou de outra resolução; 422 se o h3 é malformado.
- Carga da semente é upsert: rodar de novo não duplica nem zera nada.

## Onde ir pra mais
- Contrato dos endpoints e portas entre contextos: `app/CONTRATO.md`.
- Contagem de pontos: `zonari_api/atencao/`.
