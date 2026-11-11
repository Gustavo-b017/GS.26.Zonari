# Backend em DDD e front por feature com design system

[DECIDIDO 2026-11-11]

**Contexto.** O backend precisa de fronteiras claras entre territorio, atenção, moradia, círculo e identidade; o front precisa de um único lugar para componente visual.

**Decisão.**
- Backend: pacote `app/backend/zonari_api/` com um módulo por contexto (`identidade`, `territorio`, `atencao`, `moradia`, `circulo`) e `compartilhado/` como kernel. Cada contexto tem `dominio.py` (puro), `aplicacao.py` (casos de uso), `infra.py` (modelos e adaptadores) e `api.py` (rotas e DTOs).
- Regras: domínio não importa infra nem api; api não fala com o banco; um contexto não importa o `infra` de outro e consulta a `aplicacao` dele. Arquivo até 300 linhas.
- Front: `app/frontend/src/design-system/` é o único lugar de componente visual; `features/<contexto>/` tem `api.ts`, hooks e telas que compõem só o design system. Regra de negócio (cor do score, validação) não fica no componente visual.

**Onde está no código.**
- Regras de dependência e portas entre contextos: `app/backend/CLAUDE.md` (seções Estrutura e Regras de dependência) e `app/CONTRATO.md` (tabela de portas).
- Design system e regra de tela: `app/frontend/CLAUDE.md` (seções Estrutura e Regras).
