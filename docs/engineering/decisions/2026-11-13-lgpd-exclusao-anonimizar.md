# LGPD: exclusão de conta e de casa com anonimização

[DECIDIDO 2026-11-13]

**Contexto.** Faltava rota para o morador excluir a própria conta e a casa (LGPD: direito de eliminação). Havia a dúvida entre apagar tudo ou anonimizar o que é coletivo (pontos e confirmações usados no score da comunidade).

**Decisão.**
- Regra = **anonimizar**. `DELETE /api/me` (com senha) apaga usuário, casa, convites, vínculos do círculo, posição ao vivo e compartilhamentos, numa única transação. Pontos e confirmações ficam sem autor (NULL).
- `DELETE /api/casa` apaga só a casa.
- Lat/lng exatos da casa são mantidos e documentados [DECIDIDO 2026-11-13]: servem para o mapa mostrar a casa ao próprio morador e para calcular o hexágono (h3) que define o nível de atenção. Nunca são expostos a outros moradores; o círculo vê só o nível em texto. A exclusão de casa ou de conta apaga lat/lng e h3.

**Por quê.** Anonimizar preserva a contagem de confirmações, a gravidade e o score, que são dado coletivo, sem vincular nada ao morador excluído.

**Consequência.** Ponto criado por quem excluiu a conta aparece sem autor e nunca é `meu` para ninguém. A migração de schema (`autor_id` e `usuario_id` nullable, PK de `confirmacoes`) está em `app/CONTRATO.md`.

**Onde está.**
- Regra, endpoints e SQL de migração: `app/CONTRATO.md`, seção "Exclusão de conta e de casa (LGPD)" e "Casa do morador". Não duplicar aqui.
- Código: `app/backend/zonari_api/identidade/aplicacao.py` (`excluir_conta`), `moradia/aplicacao.py` (`excluir_casa`), `circulo/aplicacao.py` (`eliminar_do_usuario`).
