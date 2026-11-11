# Integração da IA Generativa com o app

Status: aberto · levantado em 2026-11-11

**O que é.**
- O bot e o aviso do hexágono existem como CLI em `Entregaveis/IA.Generativa` (`zonari_ia`).
- Nenhum código de `app/backend/zonari_api` nem de `app/frontend/src` importa ou chama `zonari_ia` (busca sem ocorrência).
- `Entregaveis/IA.Generativa/CLAUDE.md:22`: "O app final (React + Supabase) NÃO existe; não afirmar o contrário". A integração não está feita.

**Por que importa.** O aviso por hexágono e o bot de dúvidas não chegam ao morador: a IA fica só na entrega da disciplina.

**Em jogo.** Onde o bot aparece (tela no front, rota no backend ou só o aviso no mapa) e se o aviso é gerado sob demanda ou pré-computado. Ambas as escolhas mudam o contrato da API.

**Caminho provável.** Decidir o ponto de integração com o dono do produto antes de codificar; a fatia de código vai depois.

**Como fechar.** Registrar a decisão de produto em `docs/engineering/decisions/`, depois implementar a integração e atualizar `app/CONTRATO.md` e os `CLAUDE.md` de `app/backend` e `app/frontend`.

**Dono.** Dono do produto (decisão) e equipe de app (implementação).
