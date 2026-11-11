# features/localizacao: compartilhar posição com o círculo

- `api.ts`: `/localizacao/*` (compartilhamento GET/PUT, posição PUT, membros GET) e `PosicaoMembro`.
- `useCompartilhamento.ts`: store de módulo + `useSyncExternalStore`; um só estado para App e tela do Círculo. `membroIds` null = carregando; lista vazia = desligado. `definir` lança `ApiError` e só muda o estado no sucesso (422 = id fora do círculo). `zerarCompartilhamento()` volta ao inicial e incrementa `geracao`, descartando respostas em voo de `recarregar`/`definir` da sessão anterior; chamado no cleanup do `EnvioPosicao` (desmonta ao sair da sessão e ao alternar com `#casa`; a nova instância recarrega no mount).
- `EnvioPosicao.tsx`: montado no `App` só com sessão (também na tela `#casa`). Com `membroIds.length > 0` usa `watchPosition` (alta precisão) e envia no máximo 1 posição a cada 20 s (a primeira imediata); para o watch ao desligar/desmontar. 409 recarrega o estado. Indicador (`Nota` + "Parar" = `definir([])`) acima da TabBar; permissão negada troca o texto por aviso.
- `CamadaMembros.tsx`: montada no `MapaScreen`; busca `/localizacao/membros` ao montar e a cada 20 s (pausa com `document.hidden`), um marker MapLibre por `usuario_id` (inicial + primeiro nome), falha de rede mantém os últimos; não move a câmera.

## Regras

- Só funciona com o app aberto: não há envio em segundo plano (aba fechada ou tela bloqueada interrompe a posição).
- Nada é enviado com compartilhamento desligado.
