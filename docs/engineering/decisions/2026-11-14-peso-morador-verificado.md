# Peso de morador verificado no score

[DECIDIDO 2026-11-14] Implementar o peso de morador verificado no score dos hexágonos.

**Contexto.** O score soma 0,08 por ponto confirmado e ativo (ver `2026-11-11-score-e-nivel.md`). Quem comprovou a moradia (foto do comprovante lida pelo OCR da Visão Computacional) é fonte mais confiável sobre o território do que quem só digitou o endereço ou marcou um pin.

**Decisão.**
- Morador verificado do território de um ponto: casa com `origem` `ocr_confirmado` ou `ocr_corrigido` e `casa.h3` em `grid_disk(h3 do ponto, RAIO_MORADOR_K)`.
- Ponto confirmado e ativo vale `0,08`; se o autor ou algum confirmador é morador verificado, vale `0,08 * PESO_MORADOR` = `0,12`. O ponto conta uma vez, não soma por pessoa.
- Sem casa, casa `digitado`/`manual`, casa fora do raio ou autor/confirmador anonimizado (NULL, LGPD): peso normal, nunca erro.
- Mapa (`listar`) e detalhe/nível da casa (`score_de`) usam a mesma regra.
- `PESO_MORADOR = 1,5` e `RAIO_MORADOR_K = 1` são o padrão inicial, ajustável sem mudar o contrato. Sem coluna ou tabela nova.

**Onde está no código.**
- `app/backend/zonari_api/territorio/dominio.py`: `PESO_MORADOR`, `RAIO_MORADOR_K`, `score(base, confirmados, com_morador=0)`, `morador_verificado`.
- `app/backend/zonari_api/atencao/aplicacao.py`: `confirmados_com_morador_por_h3` (3 queries).
- `app/backend/zonari_api/territorio/aplicacao.py`: `score_de` e `listar`.
- Testes: `app/backend/tests/territorio/test_morador_verificado.py`. Contrato: `app/CONTRATO.md` ("Regra de cor e score").
