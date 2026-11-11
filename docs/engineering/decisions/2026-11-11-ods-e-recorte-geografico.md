# ODS declarados e recorte geográfico por espaço localizado

[DECIDIDO 2026-11-11]

**Contexto.** O enunciado da GS exige que cada projeto declare os ODS aos quais está conectado (`docs/oficial/desafio-gs-citizentech.md`, seção 1). Até aqui o plano e os textos descreviam o recorte como "quarteirão", o que pode ser lido como rotular uma área inteira.

**O que foi decidido pelo dono:**
- ODS declarados: ODS 9 (Indústria, inovação e infraestrutura) e ODS 11 (Cidades e comunidades sustentáveis).
- Recorte: "não é por quarteirão, mas sim por um espaço geográfico pensando em melhorar a segurança da região sem estigmatizar um quarteirão inteiro, indo somente onde realmente acontece o problema localizado".
- Na prática: o Zonari olha para o hexágono H3 de resolução 9 (~170 m) e para os pontos de atenção dentro dele. Nunca rotula quarteirão nem bairro inteiro.

**Consequência e onde está no código:**
- Resolução fixa: `app/backend/zonari_api/compartilhado/geo.py:4` (`H3_RES = 9`).
- Pontos de atenção: `app/backend/zonari_api/atencao/dominio.py:6` (`TIPOS_PONTO`); agrupamento a 50 m e expiração em 30 dias descritos em `app/backend/zonari_api/atencao/CLAUDE.md`.
- Textos alinhados a esta decisão: `README.md` (Ficha Técnica, campos "Cidadão e território" e "ODS conectados"), `docs/canvas/plano-do-produto.md` e `Entregaveis/IA.Generativa/base_conhecimento/00-visao-geral.md`.
- Evidências e JSON de exemplo da IA Generativa são registro histórico e não foram reescritos.
