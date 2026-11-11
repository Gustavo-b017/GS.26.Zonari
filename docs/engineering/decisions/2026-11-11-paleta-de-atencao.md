# Paleta de atenção (escala contínua)

[DECIDIDO 2026-11-11]

**Contexto.** O PoC (`docs/canvas/prompt-poc-lovable.md`) pedia paleta "sem vermelho vivo" e níveis verde/amarelo/laranja. O dono pediu uma escala contínua que chegue ao vermelho.

**Decisão.**
- Cor contínua por score: 0 = verde `#2EAD5B`, 0,5 = amarelo `#F2C230`, 1 = vermelho `#E0453A`, interpolada.
- Substitui a regra "sem vermelho" do PoC. O PoC continua como histórico, não como fonte.
- Vocabulário "atenção" mantido; nunca "perigo".
- Cor de atenção sempre acompanhada de texto; texto em cima da cor é escuro e contraste AA.

**Onde está no código.**
- `app/frontend/src/features/territorio/cor.ts:3-6`: `corDoScore` com as três cores; única fonte da regra de cor.
- `app/frontend/CLAUDE.md:33-34`: regras de texto e contraste sobre as cores.
- `docs/canvas/prompt-poc-lovable.md:37,60,68`: texto histórico que pedia a paleta antiga.
