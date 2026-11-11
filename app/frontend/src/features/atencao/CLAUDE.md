# features/atencao: pins de pontos de atenção

Pins sobre o mapa de calor, relato de ponto novo e confirmação do ponto de outro morador. Contrato em `app/CONTRATO.md` (Ponto de atenção, Agrupamento por proximidade e gravidade, `/api/pontos*`).

- `api.ts`: `listarPontos(bbox, sinal)` (via `requisitar` com `sinal`), `criarPonto`, `confirmarPonto`, `ocultarPonto`; `ROTULO_TIPO` e `ROTULO_GRAVIDADE` (textos).
- `usePontos.ts`: `usePontos(mapa, versao)` busca por bbox ao montar e em `moveend` (debounce 300 ms), cancela a requisição anterior com `AbortController`; `versao` nova força recarga.
- `CamadaPontos.tsx`: `PontosNoMapa({ mapa, versao, onMudou, visivel = true, tipo = null })`, montado por `MapaScreen` dentro do `MapaPalco`. Contém a camada, o detalhe do pin, o Fab e o fluxo de relatar. Exporta `pontoNoToque(mapa, point)` (usada também pelo `MapaScreen` para um toque em pin não abrir o hexágono); consulta só camadas visíveis, então retorna `undefined` com `visivel=false`.
  - `visivel=false`: as 4 camadas (grupo, miolo, número, pin) ficam com `visibility: none` e o clique no pin/bolha é ignorado; o Fab "Relatar" e o fluxo de relatar seguem ativos.
  - `tipo`: filtra os pontos antes do `setData` da fonte clusterizada (contagem/gravidade das bolhas refletem só o tipo); trocar o tipo não refaz a requisição.
  - Fonte GeoJSON `pontos` com `cluster: true`, raio 50, `clusterMaxZoom` 16, `clusterProperties.maxG` = maior gravidade (1/2/3). Bolha = anel na cor da maior gravidade (tokens `--gravidade-*`) + miolo branco com a contagem; toque aproxima (`getClusterExpansionZoom`). Fonte do número reaproveitada de uma camada de texto do estilo base (glifos).
  - Pin = imagem por tipo x gravidade desenhada em canvas a partir de `TRACOS_PICTOGRAMA` (mesmo dado do chip); espessura do anel cresce com a gravidade; não confirmado = `icon-opacity` 0,6.
  - Relatar: Fab "Relatar" > etapa `posicionar` (mira fixa no centro + "Usar minha localização" opcional, com tratamento de negação) > "Confirmar local" captura o centro > `NovoPontoSheet`. "Mudar o local no mapa" volta à mira sem perder o formulário.
- `NovoPontoSheet.tsx`: chips de tipo (obrigatório), descrição (contador 140), envio. Resposta com `agrupado` vira "Já havia um relato igual aqui: contamos o seu como confirmação."; erros (409, 422...) mostram `ApiError.erros` (ou a mensagem) em `Alert`; 422 de validação vem já em PT-BR pelo `api-client`. Sucesso anuncia via `Alert` (role=status) e chama `onMudou`.
- `ListaPontos.tsx`: lista com tipo, descrição, confirmações, gravidade em texto (`Badge`) e "Confirmar" (`!meu && !ja_confirmei`), senão "Você relatou"/"Você confirmou". Usada no detalhe do pin e em `territorio/DetalheHexagono`.
  - Moderação: se `usuario.papel === 'operador'` (via `useSessao`), botão danger "Ocultar ponto" abre confirmação em BottomSheet e chama `ocultarPonto`. Sucesso = `Alert` role=status (`MSG_OCULTADO`), depois `onOcultado` (opcional; o pin fecha o detalhe e mostra o aviso) e `onMudou`. Erro (403/404) fica no sheet. Morador não vê o botão; a regra é do backend.

Cuidados:
- A mira some quando o formulário abre: o sheet modal cobre o centro do mapa, então o local é capturado antes (dois passos).
- `onMudou` (criar/confirmar) incrementa `versao` no `MapaScreen`: recarrega pins, hexágonos (score) e remonta o detalhe aberto.
- Fab usa `bottom: 3.5rem` para ficar acima da atribuição do mapa em 320 px.
- Ponto do mesmo tipo a até 50 m vira confirmação no backend (200 + `agrupado`); o front só reflete.
