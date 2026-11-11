# Filtro de dado pessoal na descrição: números e domínio por extenso

Status: aberto · levantado em 2026-11-11

**O que é.** `app/backend/zonari_api/atencao/dominio.py:17-21` recusa CPF, telefone, e-mail e placa escritos com dígitos, e `:24` recusa sequência de 10 a 11 dígitos sem pontuação. Não cobre:
- telefone escrito por extenso (ex.: "nove um dois...");
- "dot com" em inglês (só "ponto com" e "com.br" são pegos, em `:21`).

**Por que importa.** A descrição é visível no mapa a outros moradores. Um telefone ou e-mail por extenso passa e fica público, contra a regra de `app/CONTRATO.md:80`.

**Em jogo.** Quanto de falso positivo aceitar (frases comuns com números) em troca de cobertura. Não há decisão de produto já tomada sobre o limite.

**Caminho provável.** Ampliar os padrões em `dominio.py` com testes unitários dos casos por extenso; manter a validação na camada de domínio, não na UI.

**Como fechar.** Acrescentar os padrões e testes em `app/backend/tests` cobrindo os casos acima e a frase de controle sem dado pessoal. Atualizar `app/backend/CLAUDE.md` se a regra mudar.

**Dono.** Equipe de backend.
