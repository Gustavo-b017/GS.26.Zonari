# Score por hexágono e nível de atenção

[DECIDIDO 2026-11-11]

**Contexto.** A gold do pipeline calcula o `indice_atencao` com BOs e relatos dos últimos 90 dias. O app precisa refletir também os pontos confirmados por moradores.

**Decisão.**
- `score` (0..1) por hexágono = percentil do `indice_atencao` da gold + 0,08 por ponto de atenção confirmado e ativo no hexágono (0,12 quando o autor ou um confirmador é morador verificado do território, ver `2026-11-14-peso-morador-verificado.md`), limitado a 1. Arredondado em 4 casas.
- `nivel` derivado do score, com os mesmos cortes da gold: `baixo` < 0,5 <= `moderado` < 0,9 <= `elevado`.
- O `nivel_atencao` do CSV é ignorado pelo app: o nível é recalculado a partir do score, que inclui os pontos confirmados.

**Onde está no código.**
- `app/backend/zonari_api/territorio/dominio.py:4-6`: `PESO_CONFIRMACAO = 0.08`, `LIMITE_MODERADO = 0.5`, `LIMITE_ELEVADO = 0.9`; `:11` docstring da regra do score.
- `Entregaveis/Dados/CLAUDE.md:15`: origem do percentil (`score` da semente).
- `app/CONTRATO.md:72-75`: definição e colunas da semente.
