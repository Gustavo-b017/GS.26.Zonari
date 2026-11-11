# Agrupamento de pontos, gravidade e calor agregado

[DECIDIDO 2026-11-11]

**Contexto.** O app não deve calcular nem desenhar milhares de ocorrências individuais. BOs já chegam agregados por hexágono H3 res 9 desde a gold.

**Decisão.**
- Criação de ponto: novo ponto do mesmo tipo a até 50 m de um ponto ativo vira confirmação do existente (200 com `agrupado: true`). Se quem envia é o autor ou já confirmou, 409 "Você já relatou isto aqui.".
- Gravidade (derivada no domínio): `baixa` = 0 confirmações, `media` = 1 a 2, `alta` = 3 ou mais.
- Mapa de pins: cluster com raio de 50 px até zoom 16; a bolha mostra a quantidade e a cor da maior gravidade do grupo.
- Mapa de calor: zoom >= 13 desenha res 9; zoom 11-12 agrega no pai res 8; zoom < 11 no pai res 7. Score do grupo = máximo dos filhos.

**Onde está no código.**
- `app/backend/zonari_api/atencao/dominio.py:9` (`DISTANCIA_AGRUPA_M = 50.0`) e `:89-92` (`gravidade`).
- `app/backend/zonari_api/atencao/aplicacao.py:12` (mensagem 409) e `:102` (retorno com `agrupado`).
- `app/frontend/src/features/atencao/CamadaPontos.tsx:57-60`: cluster, raio, zoom máximo e `clusterProperties`.
- `app/frontend/src/features/territorio/CamadaCalor.ts:17-18` (resolução por zoom) e `:24` (`cellToParent`).
