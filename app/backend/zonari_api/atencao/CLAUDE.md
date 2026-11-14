# atencao (pontos de atenção)

Pins que moradores criam no mapa (luz apagada, rua deserta, calçada ruim, outro). Um ponto entra no score só depois de 1 confirmação de outro morador, e some ao expirar (30 dias) ou ser ocultado por operador. Relato do mesmo tipo a até 50 m de um ponto ativo vira confirmação dele (agrupamento).

## Arquivos
- `dominio.py`: tipos, descrição (<=140, recusa CPF/telefone/e-mail/placa por regex, mais sequência de 10-11 dígitos após tirar pontuação/espaços e e-mail por extenso ("arroba ... ponto/dot com", "[at]", "dot com") e telefone por extenso (8+ palavras-dígito seguidas); não é detector completo), local (bbox de SP), `interpretar_bbox`, haversine (`distancia_m`, `esta_perto` <= 50 m), validade, `gravidade` (baixa 0 / media 1-2 / alta >=3), `motivo_nao_confirmar`, `ja_relatou`. Puro.
- `aplicacao.py`: `criar` (agrupa ou cria), `confirmar`, `ocultar`, `listar_bbox` (públicos), e as portas `confirmados_ativos_por_h3(db, h3s=None)` (com `h3s` filtra por hexágono), `confirmados_com_morador_por_h3` (h3 -> (confirmados, com morador verificado), 3 queries, lê `moradia.infra.Casa` por import local; é a que o score usa) e `pontos_do_hex(db, h3, usuario_id)` usadas por `territorio`. Lança `PontoNaoEncontrado` (404) e `ConfirmacaoRecusada` (409).
- `infra.py`: `Ponto` (`oculto`, `expira_em`, `h3` indexado) e `Confirmacao` (PK `id`, unique ponto+usuario; `usuario_id` NULL = conta excluída). `Ponto.autor_id` é nullable pelo mesmo motivo. `anonimizar_do_usuario` (LGPD) zera autor/usuário sem mexer em contagem, gravidade ou score.
- `api.py`: `/api/pontos` (GET bbox com token opcional, POST 201 ou 200 quando agrupa, confirmar, ocultar só operador).
- Testes: `app/backend/tests/atencao/`.

## Não quebrar
- "Ativo" = `not oculto and expira_em > agora()`. Toda leitura (lista, hex, porta de score, candidatos de agrupamento) filtra por isso via `_visiveis()`.
- Agrupamento: candidatos vêm só do próprio h3 e dos vizinhos (`grid_disk` k=1), depois filtro de distância. Ao agrupar, autor ou quem já confirmou recebe 409 "Você já relatou isto aqui.".
- `confirmado` = `confirmacoes >= 1`; o score conta pontos confirmados e ativos, não confirmações.
- `confirmar` e `ocultar` em ponto oculto ou expirado respondem 404 (ambos usam `_visivel`).
- Autor não confirma o próprio ponto; cada morador confirma uma vez (checado antes e, em corrida, pelo IntegrityError).
- `GET /api/pontos` com token inválido ou sem token responde como anônimo (`meu`/`ja_confirmei` false).
- Mudar a bbox, o raio de 50 m ou o regex de dado pessoal só em `dominio.py`.

## Onde ir pra mais
- Regra de cor/score: `territorio/aplicacao.py` (consome as portas acima). Contrato: `app/CONTRATO.md` ("Ponto de atenção", "Agrupamento por proximidade e gravidade").
