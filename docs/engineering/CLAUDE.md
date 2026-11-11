# docs/engineering

Registro de engenharia do Zonari, em duas pastas separadas pelo ESTADO do item:

- `decisions/`: questão FECHADA pelo dono. Não reabrir sem o dono. Índice: `decisions/CLAUDE.md`.
- `pending/`: questão ABERTA (falta o dono decidir ou falta construir). Cada item traz "como fechar". Índice: `pending/CLAUDE.md`.

Não é planejamento nem fonte da verdade de arquitetura. A arquitetura implementada está nos `CLAUDE.md` de `app/backend` e `app/frontend`; o contrato enquanto o MVP é construído está em `app/CONTRATO.md`.

Regras:
- Um arquivo por item, nome `AAAA-MM-DD-slug.md` (data do levantamento).
- Criou, moveu ou apagou arquivo → atualiza o índice da pasta na mesma fatia.
- Pendência que fecha: vira decisão em `decisions/` (se tiver valor próprio) ou some; sai de `pending/`.
