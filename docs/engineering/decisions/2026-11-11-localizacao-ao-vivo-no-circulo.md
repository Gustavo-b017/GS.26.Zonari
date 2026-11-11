# Localização ao vivo no círculo

[DECIDIDO 2026-11-11]

**Contexto.** A pendência de localização em tempo real no círculo foi antecipada pelo dono: entra no MVP agora, antes da GS. Revisa a decisão `2026-11-11-circulo-membros-nivel-da-casa.md`, que dizia que o círculo nunca vê localização.

**Decisão.**
- Desligado por padrão. Nada é enviado sem o morador ligar o compartilhamento.
- Allowlist por membro: o morador escolhe com quais membros compartilha. "Todo o círculo" é a lista com todos os ids atuais. Membro novo do círculo não entra sozinho.
- Consentimento explícito antes do primeiro envio.
- Só a última posição é guardada (sem histórico). Vale por 120 s; posições vencidas são apagadas nas leituras.
- Envio a cada 20 s, só com o app aberto (limite de PWA: não há envio em segundo plano).
- Indicador fixo enquanto envia, com "Parar".
- Remover um membro do círculo apaga o compartilhamento nos dois sentidos; quem ficar sem nenhum perde a posição.
- Autorização no backend: quem não está na allowlist nunca recebe a posição. A tela não decide.
- Não muda: lat, lng e h3 da casa continuam visíveis só ao próprio morador.

**Onde está no código.**
- Backend: `app/backend/zonari_api/localizacao/`. TTL e limite de membros em `dominio.py:4-5`; `aplicacao.py:40-54` (`membros_ao_vivo`: filtra por autorização e por círculo atual); `aplicacao.py:57-63` (`esquecer_vinculo`); rotas em `api.py:37-61`.
- Remoção: `app/backend/zonari_api/circulo/aplicacao.py:60-70` chama `esquecer_vinculo` antes do commit.
- Frontend: `app/frontend/src/features/localizacao/` (`EnvioPosicao.tsx:7` intervalo de 20 s e `:29` `watchPosition`; `CamadaMembros.tsx`) e `app/frontend/src/features/circulo/CompartilharLocalizacao.tsx:36` (consentimento no primeiro compartilhamento).
- Detalhe: `app/backend/zonari_api/localizacao/CLAUDE.md` e `app/frontend/src/features/localizacao/CLAUDE.md`.
