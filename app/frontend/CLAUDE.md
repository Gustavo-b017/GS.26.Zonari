# app/frontend: Zonari (React + Vite + TS, mobile-first)

Front do MVP. Consome a API do `app/backend` (contrato em `app/CONTRATO.md`). Build vai para `dist/`, servido pelo FastAPI.

## Como rodar

- `npm install`
- Completo (API + front juntos): `node app/dev.mjs` na raiz do repo.
- `npm run dev`: Vite na porta padrão, `/api` vai por proxy para `http://localhost:8000`.
- `npm run build`: `tsc --noEmit` + `vite build`. Precisa estar verde antes de entregar.

Stack: React 19, Vite 8, TypeScript 6. `maplibre-gl` e `h3-js` são usados por `features/territorio`. Sem lib de UI, sem Tailwind.

## Estrutura (src/)

- `design-system/`: ÚNICO lugar de componente visual.
  - `tokens.css`: tokens (`:root`) e base (reset, body, foco, safe-area).
  - `styles/`: estilos dos componentes (classes `botao`, `campo`, `cartao`, `alerta`, `tabbar`, `sheet`...), um arquivo por grupo (`layout`, `formularios`, `primitives`, `sheet`, `listas`, `mapa`, `atencao`, `circulo`, `opcao`, `chat`, `detalhe`), <= 300 linhas cada; `index.css` os importa na ordem da cascata.
  - `primitives/`: Button (+IconButton), Campo (Input + Field), Icon (set SVG inline), Pictograma (tipos de ponto, também usado no canvas do mapa), Textarea, Badge, Card (`titulo` opcional vira h2), Spinner.
  - `components/`: TabBar, ScreenHeader, Alert, EmptyState, BottomSheet, Fab, BotaoMapa (botão quadrado só ícone no topo direito do `.mapa`; props `icone`/`rotulo`/`onClick`/`ativo?`, `aria-haspopup="dialog"` + `aria-expanded`), OpcaoCartao (escolha com ícone + título + descrição; com `onEscolherArquivo` vira rótulo de input de foto), ChipGroup (radios em chips), Mira (pin fixo no centro do mapa), Avatar (iniciais, cor neutra pelo nome), Nota (aviso inline compacto com ação), Secao (título h2 ou h3 via `nivel` + contagem), Texto (apoio pequeno, ícone opcional), Estatistica (número grande + rótulo, 3 em grid na aba Perfil; `largo` ocupa a linha), NivelDestaque (cabeçalho do detalhe do hexágono: local, nível em texto, medidor de 3 segmentos, apoio; `styles/detalhe.css`), ListaPassos (recomendações com check), Balao (mensagem de conversa; `minha`, `rodape`), Interruptor (switch liga/desliga em linha, `<button role="switch">`, props `ligado`/`onMudar`/`rotulo`/`descricao?`/`desabilitado?`; `styles/interruptor.css`), PerfilCabecalho (linha: Avatar `grande` 72px à esquerda + bloco com nome h1 e e-mail truncados com reticências + selo opcional); estilos em `styles/perfil.css`. `ScreenHeader` aceita `alinhar="esquerda"` (padrão centro) e `tituloRef` (foco no h1 ao trocar de etapa).
  - `index.ts`: exporta tudo. Telas importam só daqui.
- `shared/`: `api-client.ts` (fetch, token Bearer, `ApiError` com `detail` PT-BR, `erros` (string[], inclui 422 Pydantic traduzido), `corpo` (JSON bruto), `sinal` (AbortSignal, AbortError não vira ApiError), 401 limpa sessão), `sessao.tsx` (contexto `SessaoProvider` / `useSessao`), `tipos.ts` (tipos do contrato).
- `features/<contexto>/`: `api.ts` (endpoints do contexto, tipados) + telas.
  - `identidade/`: `EntrarScreen`; `PerfilScreen` (cabeçalho `PerfilCabecalho`, seção "Minha participação" com 3 `Estatistica` de `GET /me/resumo` via `obterResumo`, Card "Minha casa" com Badge de `rotuloNivel` + "Ver no mapa"/"Atualizar casa" ou "Cadastrar minha casa", seção "Privacidade", `ExclusaoDados` ("Excluir casa" ghost, só com casa; "Excluir minha conta" danger; ambos com `BottomSheet` de confirmação, conta pede a senha em `DELETE /me` e chama `sair`; senha errada volta 403 e aparece no campo), "Sair" ghost; erro de resumo/casa vira texto/alerta suave).
  - `territorio/`: mapa de calor (ver `features/territorio/CLAUDE.md`). `circulo/`: `CirculoScreen` (ver `features/circulo/CLAUDE.md`).
  - `atencao/`: pins agrupados, relatar e confirmar ponto (ver `features/atencao/CLAUDE.md`). `moradia/`: ver `features/moradia/CLAUDE.md`.
  - `localizacao/`: compartilhamento de posição com o círculo e envio periódico (ver `features/localizacao/CLAUDE.md`).
  - `ia/`: resumo por IA no detalhe do hexágono e chat de dúvidas em botão flutuante (ver `features/ia/CLAUDE.md`).
- `App.tsx`: sem sessão mostra `EntrarScreen`; com sessão, shell com `TabBar`. Aba vem de `location.hash` (`#mapa`, `#circulo`, `#perfil`; `#casa` abre o cadastro em tela cheia). `ChatBot` (botão flutuante) fica em todas as telas autenticadas. Sem convite global para cadastrar casa: o Perfil tem o botão e o Círculo tem uma `Nota` própria. Telas `MapaScreen`, `CirculoScreen`, `PerfilScreen` e `CadastroCasaScreen` carregam via `React.lazy`/`Suspense` (chunks próprios; MapLibre fica só no chunk do mapa). Build: chunk de entrada ~222 kB (1,57 MB antes), `MapaScreen` 228 kB + `maplibre-gl` 1,08 MB sob demanda.
- `main.tsx`: monta `SessaoProvider` > `App` e importa `tokens.css` e `styles/index.css`.

## Regras

- Componente visual novo nasce em `design-system/`, nunca na tela. Tela não tem `style=` inline, nem `<button>`/`<input>` cru: usa `Button`, `Input`, `Field`.
- Regra de negócio não fica em componente visual. A cor do score vem de `corDoScore` em `features/territorio/cor.ts`.
- Cor de atenção (verde/amarelo/vermelho) sempre acompanhada de texto. Vocabulário: "atenção", nunca "perigo".
- Contraste AA: texto usa `--texto`, `--texto-suave` ou `--erro`; cores de atenção só como preenchimento (texto escuro em cima).
- Alvo de toque >= 44px (`--alvo-minimo`). Inputs com 16px para não dar zoom no iOS.
- Safe-area: `body` tem padding de topo/laterais; `.tabbar` tem padding inferior. Altura da página é `100dvh` (tokens.css).
- Mapa: aba Mapa = `.conteudo:has(> .mapa)` sem padding, `.mapa` com `height: 100%` (legenda/Fab flutuam por cima). Container do MapLibre precisa de seletor com especificidade > `.maplibregl-map` (o CSS dele carrega depois e põe `position: relative`, colapsando a altura). `.mapa-fixo` é `flex: 1` dentro de `.tela--cheia` (etapa pin da casa).
- Token em localStorage (`zonari.token`) com try/catch; sem storage a sessão fica só em memória.
- Cross-feature: `PerfilScreen` importa `obterCasa` de `moradia/api.ts`.
- Os tipos de `shared/tipos.ts` seguem o contrato; ids são `number` (contrato não especifica), `RespostaOcrCasa` é `Record<string, unknown>` até a Visão fixar o formato.

## Página pública não listada (`public/v/`)

- `public/v/maquete-6ebb00a0/index.html` (`/v/maquete-6ebb00a0/`): protótipo virtual da maquete, sem login, sem link na UI, `noindex`. NÃO editar à mão: é cópia escrita por `Entregaveis/Maker.Lab/prototipo_virtual/gerar.py` (regerar lá).
- Quebra se: o fallback `spa()` em `app/backend/zonari_api/main.py` perder o ramo de diretório (cai no SPA); a CSP própria `_CSP_MAQUETE` (script inline, `data:`/`blob:`) sair do middleware; o slug mudar só em um lugar (`gerar.py` e `main.py`).
