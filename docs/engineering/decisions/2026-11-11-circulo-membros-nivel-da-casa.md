# Círculo de proteção: convite e nível da casa

[DECIDIDO 2026-11-11]

**Contexto.** O círculo deve permitir que moradores acompanhem a atenção uns dos outros sem expor onde ninguém mora.

**Decisão.**
- O morador gera um código de convite de 6 caracteres, válido por 48 h. Quem entra com o código passa a ser membro mútuo.
- A lista de membros mostra nome e o nível de atenção da casa de cada membro, em texto.
- Localização (lat, lng, h3) da casa nunca sai do círculo nem aparece para membros.

**Onde está no código.**
- `app/backend/zonari_api/circulo/dominio.py:5-7` e `:27`: alfabeto sem caracteres ambíguos, 6 caracteres, validade de 48 h, geração com `secrets`.
- `app/backend/zonari_api/circulo/aplicacao.py:75`: comentário e regra de que só nome e nível saem do círculo.
- `app/backend/zonari_api/circulo/api.py`: rotas `convite`, `entrar`, `GET` e `DELETE /{usuario_id}`.
- Vínculo mútuo: o caso de uso grava as duas linhas de `MembroCirculo` (`app/backend/CLAUDE.md:61`). Detalhe em `app/backend/zonari_api/circulo/CLAUDE.md`.
