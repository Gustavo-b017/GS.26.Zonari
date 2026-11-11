# Exclusão de conta e de casa pelo morador (LGPD)

Status: aberto · levantado em 2026-11-11

**O que é.**
- Não há rota para o morador excluir a própria conta nem a casa. As rotas de identidade são só `registrar`, `login` e `me` (`app/backend/zonari_api/identidade/api.py`).
- `DELETE /api/circulo/{usuario_id}` (`app/backend/zonari_api/circulo/api.py`) remove só o vínculo de membro, não a conta.
- Dados pessoais guardados hoje: nome, e-mail, senha (bcrypt), casa com lat/lng/h3 e pontos de atenção do autor (`app/CONTRATO.md:97`, `:128-131`).

**Por que importa.** O titular tem direito de eliminação (LGPD); sem a rota, o app não atende o pedido.

**Em jogo.** O que apagar e o que manter: pontos de atenção e confirmações já feitas por outros moradores podem ser anonimizados (autor nulo) em vez de removidos, o que afeta o score e a gravidade.

**Caminho provável.** Rota autenticada de exclusão que remove conta, casa e vínculos do círculo, com a regra dos pontos definida pelo dono.

**Como fechar.** Dono define a regra de retenção dos pontos; implementar a rota em `identidade`/`moradia`/`circulo` respeitando as camadas; teste de API; atualizar `app/CONTRATO.md` e os CLAUDE.md.

**Dono.** Dono do produto (regra) e equipe de backend (implementação).
