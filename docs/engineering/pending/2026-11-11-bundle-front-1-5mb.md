# Bundle do front com um chunk de ~1,5 MB

Status: aberto · levantado em 2026-11-11

**O que é.**
- `app/frontend/dist/assets/index-BqMMn-KG.js` tem 1.533.003 bytes (medido no `dist` local nesta sessão; o `dist` não é versionado e pode não corresponder ao último build).
- `app/frontend/vite.config.ts` não define `manualChunks` nem divisão de rotas: o MapLibre entra no mesmo chunk de entrada.

**Por que importa.** Mobile com rede lenta paga o download inteiro antes da tela de entrada, que não usa o mapa.

**Em jogo.** Só custo de carregamento; sem impacto de regra de negócio. Opções: `import()` dinâmico da feature de mapa (`territorio`/`atencao`) ou `manualChunks` no Vite.

**Caminho provável.** Carregar o mapa sob demanda, mantendo a tela de entrada no chunk principal.

**Como fechar.** Aplicar code-split, rodar `npm run build` em `app/frontend` (que inclui `tsc --noEmit`) e registrar o tamanho do chunk de entrada no `app/frontend/CLAUDE.md` se a estrutura mudar.

**Dono.** Equipe de front.
