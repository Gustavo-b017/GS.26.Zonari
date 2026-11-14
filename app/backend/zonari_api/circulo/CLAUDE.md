# circulo (convite e membros do círculo de proteção)

Morador gera código de 6 caracteres (válido 48 h, uso único) e quem entra vira membro mútuo. Membro expõe só nome e `nivel_casa` em texto (nunca localização).

## Estrutura

- `dominio.py`: alfabeto do código (sem 0/O/1/I/L), `gerar_codigo` (`secrets`), validade, regras de entrada e exceções (`CodigoInvalido`, `ConviteProprio`, `JaMembro`, `NaoMembro`). Puro.
- `aplicacao.py`: `gerar_convite`, `entrar`, `listar`, `remover`. `_membro` monta `{usuario_id, nome, nivel_casa, tem_casa}`.
- `infra.py`: `Convite` (PK = código) e `MembroCirculo` (uma linha por sentido). `eliminar_do_usuario` (LGPD, usada por `identidade.excluir_conta`) apaga convites e vínculos nos dois sentidos; não há dono de círculo.
- `api.py`: `/api/circulo` (convite, entrar, listar, remover). Só traduz HTTP.

## Não óbvio

- Entrar grava as duas linhas de `MembroCirculo`; remover apaga as duas. Remover de quem não é membro = 404.
- Código é consumido por `DELETE ... rowcount`, não por leitura + delete, para não aceitar duas entradas em corrida.
- `nivel_casa` vem de `moradia.aplicacao.nivel_da_casa` com import dentro de `_membro`; `tem_casa` = `nivel_casa is not None`. Sem casa cadastrada, o nível é `None`.
- `membro_ids(db, usuario_id) -> set[int]` é a porta usada por `localizacao`. `remover` chama `localizacao.aplicacao.esquecer_vinculo` (import dentro da função) antes do commit, para o corte de localização ser atômico com a saída do círculo. `entrar` também a chama (mesma transação) antes de gravar o vínculo, para nunca herdar compartilhamento órfão.
- Expiração compara com `agora()` UTC naive, como o resto do backend.
