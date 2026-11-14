# Entrega de Generative AI: link da pasta

[DECIDIDO 2026-11-11]

**Contexto.** O enunciado da disciplina (Teams) pede a entrega da Generative AI por link do repositório.

**Decisão.**
- A entrega é o link do repositório, apontando para a pasta `Entregaveis/IA.Generativa`.
- Os prints da entrega são reais, gerados por `evidencias/prints.py`.

**Onde está no código.**
- `Entregaveis/IA.Generativa/evidencias/prints.py:20,28,81`: cenários de print e filtro por nome de cenário.
- `Entregaveis/IA.Generativa/evidencias/prints/`: 01 a 07 (`.png`).
- Ressalva: o print `04_aviso_anonimizacao.png` mostra fallback.

[DECIDIDO 2026-11-14] Regeração tentada de novo em 14/11: a chave do `.env` foi recusada (HTTP 401), sem resposta de modelo. O print 04 fica como está e é apresentado no README (seção 7, item 4) como evidência do tratamento de falha; a anonimização é mostrada pelos testes `tests/test_aviso.py:27,39`. Pendência encerrada.

**Nota.** [CONFIRMADO 2026-11-14 pelo enunciado do portal] A entrega é o link do repositório GitHub (`docs/oficial/genai-enunciado-portal.md`), com 5 itens: modelo via API, prompts, saída estruturada com tratamento de falhas, README com 5 seções e evidências de execução. O repositório precisa estar público. Prazo 19/11 às 23h59; 10 pontos.
