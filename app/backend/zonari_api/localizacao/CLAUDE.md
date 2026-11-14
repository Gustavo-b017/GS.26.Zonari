# localizacao (posição ao vivo compartilhada com membros do círculo)

Desligada por padrão. O morador escolhe (allowlist) com quais membros do círculo compartilha; só a última posição é guardada (upsert, sem histórico) e vence em 120 s. Nunca expõe h3 nem posição de quem não autorizou.

## Estrutura

- `dominio.py`: `TTL` (120 s), `MAX_MEMBROS` (50), `posicao_vigente`, `validar_destinatarios`, exceções `ForaDoCirculo` e `SemCompartilhamento`. Puro.
- `aplicacao.py`: `com_quem_compartilho`, `definir_compartilhamento`, `atualizar_posicao`, `membros_ao_vivo`, `esquecer_vinculo` (chamado por `circulo.remover`, sem commit).
- `infra.py`: `PosicaoAoVivo` (PK usuario_id) e `CompartilhamentoPosicao` (PK composta; `usuario_id` compartilha com `membro_id`). `eliminar_do_usuario` (LGPD) apaga posição e compartilhamentos nos dois sentidos.
- `api.py`: `/api/localizacao`: `GET|PUT /compartilhamento` (`{membro_ids}`), `PUT /posicao` (204), `GET /membros`. Todas exigem `usuario_atual`.

## Não óbvio

- `PUT /compartilhamento` substitui o conjunto (dedup). Id fora de `circulo.membro_ids` = 422 sem gravar. Lista vazia apaga os compartilhamentos e a minha posição. Membro novo do círculo não entra sozinho.
- `PUT /posicao` sem nenhum compartilhamento = 409 (não grava); limite 20/min por usuário.
- `GET /membros` devolve X só se há compartilhamento X→eu E X ainda é membro do círculo E a posição está dentro do TTL; apaga posições vencidas (de todos) nessa leitura e também em `PUT /posicao` (`_purgar_vencidas`, retenção sem job). Nome via `identidade.aplicacao.obter`.
- `esquecer_vinculo(a, b)` apaga os compartilhamentos nos dois sentidos; quem ficar sem nenhum perde a posição. Também chamado por `circulo.entrar`: entrar no círculo sempre começa sem compartilhamento (apaga órfão deixado por corrida com `definir_compartilhamento`).
- Datas UTC naive (`agora()`); saída com `DataUTC`.
