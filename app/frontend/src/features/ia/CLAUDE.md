# features/ia (aviso por IA e chat de dúvidas)

Consome `GET /api/ia/avisos/{h3}` e `POST /api/ia/chat` (contrato em `app/CONTRATO.md`; backend em `app/backend/zonari_api/ia/CLAUDE.md`).

- `api.ts`: `obterAviso(h3, sinal?)`, `perguntar(pergunta, sinal?)`.
- `AvisoHexagono.tsx`: `Secao` "Resumo por IA" (h3; resumo, "O que você pode fazer" em `ListaPassos`, rodapé) dentro de `DetalheHexagono` (carrega ao abrir o hexágono; aborta ao fechar). Estados: carregando (Spinner + texto), `publicado` (resumo, recomendações, rodapé "Gerado por IA"), `sem_dados` e `indisponivel` (texto neutro), erro (texto neutro; "Tentar de novo" some no 503). Nunca mostra erro cru.
- `ChatBot.tsx`: `Fab` global (classe `fab--global`, canto inferior esquerdo do `.palco` (área acima da faixa e da TabBar), mesmo `bottom` do `.fab` do Relatar, então os dois alinham; todo `BottomSheet` renderiza em portal no `body` (z 50 > FAB z 4), então qualquer sheet o cobre; some enquanto o card "escolher local" `.mira-barra` do mapa está aberto, via `.palco:has(.mira-barra)` em `chat.css`) + `BottomSheet` com `Balao`s, `Textarea` (500 caracteres; Enter envia via `requestSubmit`, Shift+Enter quebra linha) e enviar. Montado em `App.tsx` nas telas autenticadas (inclusive `#casa`). Mostra as fontes devolvidas (só o título da seção). Erro da API (inclui 503 e 429) vira `Alert` com a mensagem PT-BR.

Não quebrar: o limite de 500 caracteres espelha `ia/dominio.py`; sem testes de front (o projeto não tem runner), a verificação é `npm run build`.
