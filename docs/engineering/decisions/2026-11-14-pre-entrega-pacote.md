# Pré-entrega é só o pacote de envio

[DECIDIDO 2026-11-14]

**Contexto.** Cogitou-se indicar o status da disciplina pela pasta-mãe, movendo cada disciplina inteira entre `Entregaveis/`, `Pre.Entrega/` e `Entregue/`. Isso quebraria caminhos do app, do Docker, do CI e dos geradores, e mandaria código para a pasta de pré-entrega.

**Decisão.**
- `Entregaveis/<Disciplina>/` é a fonte completa e nunca move; app, Docker e CI não mudam.
- `Pre.Entrega/<Disciplina>/` guarda só o necessário para entregar: os arquivos que a professora corrige, soltos (sem zip, sem `.md`; o dono compacta e envia) [DECIDIDO 2026-11-17]. O checklist (o que enviar, onde, prazo 19/11/2026 23h55, links) fica em `docs/entregas/<Disciplina>.md`. `--reenvio` permite regerar com `Entregue/<Disciplina>` existente. Nada de código.
- `Entregue/<Disciplina>/` recebe o pacote depois que o dono envia. Só o dono move; nenhum agente mexe ali.
- `scripts/preparar_entrega.py <Disciplina>` gera o pacote a partir de um mapeamento único e recusa se faltar artefato obrigatório, se a disciplina já estiver em `Entregue/` ou se o escopo for indefinido (IA Generativa).
- Links para professores apontam para a raiz do repositório (ou permalink com SHA), nunca para pasta de disciplina.

**Onde está.** `scripts/preparar_entrega.py` e `scripts/test_preparar_entrega.py`; `Pre.Entrega/CLAUDE.md`; `Entregue/CLAUDE.md`; README raiz, seção "Gestão de entregas".
