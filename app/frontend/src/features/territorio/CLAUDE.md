# features/territorio: mapa de calor H3

Tela `MapaScreen` (aba Mapa): MapLibre em tela cheia (estilo CARTO Positron, zoom 10-17, inicial SP zoom 13; centraliza na casa de `GET /api/casa` só na primeira carga, nunca em recargas) + canvas de calor + `BottomSheet` com o detalhe do hexágono tocado.

- `cor.ts`: `corDoScore` (verde `#2EAD5B` 0, amarelo `#F2C230` 0,5, vermelho `#E0453A` 1, interpolado), `GRADIENTE_CSS` (usado pela `Legenda`), `rotuloNivel`. Única fonte da regra de cor.
- `CamadaCalor.ts`: `criarCamadaCalor(mapa, canvas, hexagonos)` redesenha a cada `move` via rAF: preenche hexágonos visíveis (culling por centro da célula contra `getBounds()` + 2 arestas ANTES de `map.project`; h3-js `cellToBoundary`) num canvas fora da tela e o copia ao canvas sobreposto com `ctx.filter blur` (proporcional à aresta em px) e opacidade 0,55; sem `ctx.filter` cai para CSS filter. Resolução por zoom: >=13 res 9, 11-12 res 8, <11 res 7 (`cellToParent`, score do grupo = máximo dos filhos), agregação memoizada por resolução. Contorno (linha escura, opacidade 0,06) é uma camada MapLibre atualizada na mesma resolução. Respeita devicePixelRatio.
- `useHexagonos.ts`: `useHexagonos()` (lista + casa; falha da casa não derruba; refetch mantém os dados anteriores e falha vira `erro` dentro de `ok`, mostrado no `Alert` sem apagar o calor) e `useDetalhe(h3)`; ambos devolvem `[carga, recarregar]` (`carregando | erro | ok`).
- `DetalheHexagono.tsx`: nível em texto + `Badge`, bairro, BOs 90d e por categoria, pontos de atenção (`ListaPontos` do feature `atencao`, recebe `onMudou`); vazio = "Sem registros recentes aqui"; erro com "Tentar de novo".
- `MapaScreen.tsx`: toque -> `latLngToCell(res 9)` -> detalhe. Exporta `useMapa()` (contexto `MapaContexto` com a instância do MapLibre, null até o `load`) e aceita `children`, montados só com o mapa pronto. O próprio `MapaScreen` monta `PontosNoMapa` (feature `atencao`) dentro do `MapaPalco`, recebendo o mapa por prop (evita import circular com `useMapa`). Toque em pin/bolha não abre o hexágono (`pontoNoToque`). `mudou()` (criar/confirmar ponto) incrementa `versao`: recarrega pins, hexágonos e remonta o detalhe aberto (`key`).

Cuidados:
- O Vite não resolve o worker padrão do MapLibre (404); `MapaScreen` importa `maplibre-gl-worker.mjs?worker&url` e chama `setWorkerUrl`. Sem isso o mapa fica em branco.
- Peças visuais vivem no design-system: `MapaPalco` (base + canvas + sobreposição, margem negativa cancela o padding de `.conteudo`) e `Legenda`. `.mapa__base` precisa da especificidade extra em `tokens.css` (o CSS do MapLibre força `position: relative`).
- Elementos antes de `<Tela />` em `App.tsx` (ex.: convite para cadastrar a casa) empurram o mapa para baixo.
