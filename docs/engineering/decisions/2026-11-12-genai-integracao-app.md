# Integração da IA Generativa ao app

[DECIDIDO 2026-11-12]

**Contexto.** O aviso por hexágono e o bot de dúvidas existiam só como CLI (`Entregaveis/IA.Generativa`, pacote `zonari_ia`). Pendência `2026-11-11-genai-integracao-app` (fechada por esta decisão).

**Decisão.**
- **Aviso por hexágono: sob demanda + cache.** Gera quando o morador abre o hexágono no mapa; cache de 24 h por hexágono; invalida quando entra relato novo no hexágono. Usa os relatos (pontos ativos) e os BOs reais do app. Só exibe aviso `publicavel`; senão a UI mostra estado neutro (nunca erro cru).
- **Chat: só morador logado**, botão flutuante em todas as telas autenticadas, painel de chat com as fontes do bot; rota com auth existente e limite de tentativas.

**Como ficou.**
- Backend: contexto `zonari_api/ia` (`app/backend/zonari_api/ia/CLAUDE.md`). O pacote é importado por caminho (`ZONARI_IA_PATH`), sem copiar código; a imagem copia `zonari_ia/` e `base_conhecimento/` para `/app/ia`.
- Front: `features/ia` (`AvisoHexagono`, `ChatBot`).
- Aviso também exige login (evita que anônimo gaste a cota do modelo); limites: aviso 60/h, chat 20/15 min por usuário.
- [DECIDIDO 2026-11-12] Cache persistido no banco (tabela `aviso_hexagono`, criada pelo `create_all`; substitui o cache em memória): uma linha por hexágono com assinatura, aviso, modelo e `gerado_em`; reaproveita se a assinatura bate e tem menos de 24 h, senão regenera e faz upsert. Só resposta de modelo publicável é gravada, fallback não.
- Os BOs do app são de 12 meses; o prompt do pacote espera 30 dias, então vai a média mensal.
- `OPENROUTER_API_KEY` é App Setting do Azure (`app/DEPLOY.md`); sem ela, 503 e a UI degrada.

**Consequência.** O dono cadastra a chave no Azure. Modelos free dão 429 com frequência: a UI mostra "indisponível" e o aviso é refeito na próxima abertura.
