# Contrato do MVP Zonari (andaime de construção)

Fonte única do contrato entre `app/frontend` e `app/backend` enquanto o MVP é construído.
Ao concluir, o que estiver implementado migra para os `CLAUDE.md` de cada pasta e este arquivo é removido.

## Arquitetura [DECIDIDO 2026-11-11]

- Um container no Azure App Service: FastAPI (`app/backend`) serve a API em `/api/*` e o build do React (`app/frontend/dist`) em `/`.
- Front: React + Vite + TypeScript, mobile-first (alvo 360x640, funciona em 320 px), MapLibre GL + h3-js, mapa base CARTO Positron (sem chave).
- Banco: Postgres (Supabase, só como banco) via `DATABASE_URL`; testes e dev local usam SQLite (`sqlite:///./zonari.db`) pela mesma URL.
- Auth própria: JWT (HS256, `JWT_SECRET` por env), senha com bcrypt. Papéis: `morador` (padrão) e `operador` (modera pontos).
- IA Generativa: o backend importa `zonari_ia` de `Entregaveis/IA.Generativa` (via `ZONARI_IA_PATH`), sem copiar código; contexto `ia/`.
- Visão: o backend importa `pipeline` e `geo` de `Entregaveis/Visão.Computacional` (via `PYTHONPATH`), sem copiar código.
- Dados: semente `app/backend/seed/hexagonos.csv` exportada da gold do pipeline (`Entregaveis/Dados`).
- H3 resolução 9, São Paulo. Vocabulário: "atenção", nunca "perigo".

## Backend em DDD [DECIDIDO 2026-11-11]

Pacote `app/backend/zonari_api/`, um módulo por contexto delimitado, sempre com as mesmas 4 camadas:

```
zonari_api/
  main.py                    # composição: cria o app, inclui os routers de cada contexto, serve o front
  compartilhado/             # kernel compartilhado: config.py, db.py (Base, engine, get_db), seguranca.py (JWT/bcrypt, usuario_atual, exigir_operador), geo.py (h3 res 9)
  identidade/                # Usuario, papéis, registrar/login/me
  territorio/                # Hexagono, score e nível (regra de cor), carga da semente
  atencao/                   # Ponto de atenção, Confirmacao, expiração, moderação
  moradia/                   # Casa do morador, comprovante (adaptador da Visão), pin manual
  circulo/                   # Convite, MembroCirculo, nível da casa dos membros
  localizacao/               # Posição ao vivo, allowlist de compartilhamento (última posição, TTL 120 s)
  ia/                        # Aviso por hexágono e chat de dúvidas (adaptador do pacote zonari_ia, avisos persistidos)
  <contexto>/
    dominio.py               # entidades/objetos de valor/regras PURAS (sem FastAPI, sem SQLAlchemy); testadas sem banco
    aplicacao.py             # casos de uso: orquestram domínio + repositório; recebem Session/portas por parâmetro
    infra.py                 # modelos SQLAlchemy (tabelas do contexto) + repositório + adaptadores externos
    api.py                   # APIRouter + DTOs Pydantic de entrada/saída; só traduz HTTP <-> caso de uso
```

Regras: domínio não importa infra nem api; api não fala com o banco direto (chama aplicacao); um contexto não importa o `infra` de outro: consulta o outro pela `aplicacao` dele (ex.: circulo pede o nível da casa a `moradia.aplicacao`, que pede o score a `territorio.aplicacao`). Regra de negócio fica em `dominio.py` com teste unitário; os testes de API cobrem o fluxo HTTP. Arquivo <= 300 linhas; se um contexto crescer, a camada vira pasta.

### Portas entre contextos (funções públicas de `aplicacao.py`; `db` = Session)

| Contexto | Expõe | Usa |
|---|---|---|
| territorio | `score_de(db, h3) -> tuple[float, str]` (score, nivel; h3 fora da semente = score só dos pontos); `carregar_semente(db, caminho_csv) -> int` (idempotente; chamada no lifespan do `main.py`) | `atencao.aplicacao.confirmados_com_morador_por_h3` |
| atencao | `confirmados_ativos_por_h3(db, h3s: list[str] \| None = None) -> dict[str, int]`; `confirmados_com_morador_por_h3(db, h3s=None) -> dict[str, tuple[int, int]]` (confirmados, com morador verificado; lê `moradia.infra.Casa`); `pontos_do_hex(db, h3, usuario_id: int \| None) -> list[dict]` (formato `ponto`) | `compartilhado.geo.celula` |
| moradia | `tem_casa(db, usuario_id) -> bool`; `nivel_da_casa(db, usuario_id) -> str \| None` | `territorio.aplicacao.score_de`; Visão (`pipeline.executar.processar`, `geo.geocodificar`) num adaptador em `moradia/infra.py` |
| circulo | `membro_ids(db, usuario_id) -> set[int]` (ids dos membros atuais) | `identidade.aplicacao.obter`, `moradia.aplicacao.nivel_da_casa`, `localizacao.aplicacao.esquecer_vinculo` (em `remover`, import dentro da função) |
| localizacao | `esquecer_vinculo(db, a, b)` (sem commit; chamado por `circulo.remover`) | `circulo.aplicacao.membro_ids`, `identidade.aplicacao.obter` |
| identidade | `obter`, `tem_casa` (delegando a `moradia.aplicacao.tem_casa`, import dentro da função para não criar ciclo) | - |

Para evitar ciclo de import entre contextos, a chamada a outro contexto é feita com import dentro da função.

## Frontend: features + design system [DECIDIDO 2026-11-11]

```
app/frontend/src/
  design-system/             # ÚNICO lugar de componente visual: tokens.css, primitives (Button, IconButton, Input, Field, Select, Textarea, Badge, Card, Spinner, Icon), components (BottomSheet, TabBar, EmptyState, Alert, Toast, ScreenHeader). Não conhece API, usuário nem regra de negócio.
  shared/                    # api-client (fetch, token, erro), sessão (auth context), utilitários
  features/<contexto>/       # identidade, territorio (mapa de calor), atencao (pins), moradia (cadastro da casa), circulo, localizacao (compartilhar posição com o círculo)
    api.ts                   # chamadas do contexto (tipos do contrato)
    use*.ts                  # hooks de estado/dados
    *Screen.tsx / partes      # telas compõem SÓ componentes do design-system
  App.tsx                    # shell e navegação por abas
```

Regras: tela nunca cria botão/input/dialog/estilo inline; precisou de peça visual nova, ela nasce no design-system. Regra de negócio (cores do score, validação) não fica no componente visual: a cor vem de uma função do feature `territorio`.

## Deploy (requisitos já conhecidos)

- O container sobe com `uvicorn zonari_api.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*`: atrás do front-end do Azure, sem isso `request.client.host` é o IP do proxy e o limitador de tentativas bloqueia todos os usuários juntos.
- Env opcional `OPENROUTER_API_KEY` (App Setting do Azure; sem ela as rotas `/api/ia` respondem 503 e o app segue) e `ZONARI_IA_PATH` (a imagem já define `/app/ia`). Env obrigatórias em produção: `DATABASE_URL`, `JWT_SECRET` (>= 32), `ZONARI_AMBIENTE=producao` (ausente já vale produção). Imagem precisa do Tesseract com `por.traineddata` (Visão) e `VISAO_PATH` apontando para a cópia de `Entregaveis/Visão.Computacional` dentro da imagem.

## Regra de cor e score [DECIDIDO 2026-11-11]

- `score` (0..1) por hexágono = percentil do `indice_atencao_12m` da gold (BOs + relatos dos últimos 12 meses; o `indice_atencao` de 90 dias segue na gold só para a entrega de Dados) + 0,08 por ponto de atenção **confirmado e ativo** no hexágono, limitado a 1.
- **Peso de morador verificado** [DECIDIDO 2026-11-14]: se o autor ou algum confirmador do ponto é morador verificado do território do ponto, o ponto vale `0,08 * PESO_MORADOR` = 0,12 (`PESO_MORADOR = 1.5`). Morador verificado = casa com `origem` `ocr_confirmado` ou `ocr_corrigido` (comprovante lido pelo OCR) e `casa.h3` em `grid_disk(h3 do ponto, RAIO_MORADOR_K)`, `RAIO_MORADOR_K = 1` (hexágono + 6 vizinhos). Um ponto conta uma vez (não soma por pessoa). `digitado`, `manual`, sem casa, casa fora do raio ou autor/confirmador anonimizado: peso normal. Mapa e detalhe usam a mesma regra. Valores iniciais, ajustáveis em `territorio/dominio.py`.
- Cor contínua: 0 = verde `#2EAD5B`, 0,5 = amarelo `#F2C230`, 1 = vermelho `#E0453A` (pedido do dono; substitui a paleta "sem vermelho" do PoC).
- `nivel` derivado do score, mesmos cortes da gold do pipeline: `baixo` < 0,5 <= `moderado` < 0,9 <= `elevado`. O `nivel_atencao` do CSV é ignorado pelo app (o nível é recalculado a partir do score, que inclui os pontos confirmados).
- Semente: `app/backend/seed/hexagonos.csv` (colunas `h3,score,nivel_atencao,bos_12m,bos_furto,bos_roubo,bos_contra_pessoa,bos_outros,total_relatos,bairro`). Vem da execução real do pipeline (`ZONARI_FONTE=ssp`, run `ssp_todos_10`, 14/11/2026): 9.297 hexágonos, janela de 12 meses até 2026-09-30. A carga no start é upsert por `h3`: não apaga hexágono que saiu do CSV.
- Migração (create_all não altera tabela existente): antes de subir a versão com `bos_12m`, rodar no Supabase `alter table zonari.hexagonos add column bos_12m integer not null default 0; alter table zonari.hexagonos alter column bos_90d set default 0;` (compatível com a versão anterior). Depois do deploy, `alter table zonari.hexagonos drop column bos_90d;`.
- Mapa: hexágonos com contorno quase invisível; o preenchimento é desenhado num canvas sobreposto com desfoque, de modo que vizinhos de cores diferentes formam degradê (mapa de calor).
- Hexágono sem dados (`estimado: true` em `/api/hexagonos`): célula fora da semente com >= 3 vizinhos de `h3.grid_ring(h3, 1)` na semente com `score_base > 0` usa a média deles como base; score = `min(1, base + 0,08 * confirmados da própria célula)`, nível pela regra normal, `bos_12m` 0, `bairro` null. Estimativa não entra na média de outra célula; célula da semente é sempre `estimado: false`.

## Ponto de atenção (pin)

- Tipos: `luz_apagada`, `rua_deserta`, `calcada_ruim`, `outro`. Descrição opcional, até 140 caracteres, recusada se contiver CPF, telefone, e-mail ou placa.
- Conta no score só depois de 1 confirmação de outro morador (o autor não confirma o próprio; cada morador confirma uma vez). Expira 30 dias após a criação.
- `operador` pode ocultar um ponto (moderação).

## Agrupamento por proximidade e gravidade [DECIDIDO 2026-11-11]

Objetivo: não calcular nem desenhar milhares de ocorrências individuais.
- BOs: já chegam agregados por hexágono H3 res 9 desde a gold do pipeline (o app nunca vê BO individual).
- Pontos na criação: novo ponto do **mesmo tipo a até 50 m** de um ponto ativo vira **confirmação do existente** em vez de criar outro (resposta 200 com o ponto existente e `agrupado: true`; se quem envia é o autor ou já confirmou, 409 "Você já relatou isto aqui."). Assim 10 vizinhos relatando o mesmo poste geram 1 ponto com 9 confirmações.
- `gravidade` do ponto (derivada, no domínio): `baixa` = 0 confirmações, `media` = 1 a 2, `alta` = 3 ou mais. Campo novo no tipo `ponto`.
- Mapa, pins: fonte GeoJSON do MapLibre com `cluster: true` (raio 50 px, até zoom 16); a bolha mostra a quantidade de pontos e a cor da **maior gravidade** do grupo (`clusterProperties`); toque na bolha aproxima.
- Mapa, calor: zoom >= 13 desenha res 9; zoom 11-12 agrega no pai res 8; zoom < 11 no pai res 7 (h3-js `cellToParent`), com score do grupo = **máximo** dos filhos (não esconder um hexágono elevado na média).

## Casa do morador

- Três entradas [DECIDIDO 2026-11-11]: (a) foto do comprovante -> OCR (Visão) -> morador confirma ou corrige (origem `ocr_confirmado`/`ocr_corrigido`); (b) morador digita o endereço (origem `digitado`, mesma rota `POST /api/casa/confirmar`); (c) marca direto no mapa (`POST /api/casa/manual`, origem `manual`). (a) e (b) passam pela validação e geocodificação da Visão.
- Se `endereco_nao_localizado`, o morador arrasta o pin no mapa e confirma.
- Guarda `lat`, `lng` e `h3` da casa visíveis **só para o próprio morador**; a foto nunca é gravada; o círculo vê só o nível de atenção em texto.

## Exclusão de conta e de casa (LGPD) [DECIDIDO 2026-11-13]

- Regra = **anonimizar**. `DELETE /api/me` com a senha no corpo (limite de confiança) apaga numa transação: usuário, casa (lat/lng/h3), convites, vínculos do círculo (nos dois sentidos), posição ao vivo e compartilhamentos. Contas dos outros membros não mudam.
- Círculo não tem dono (vínculo é mútuo): excluir a conta só desfaz os vínculos dele; o círculo dos outros segue existindo.
- Pontos criados ficam com `autor_id` NULL; confirmações dadas ficam com `usuario_id` NULL. Contagem de confirmações, gravidade e score não mudam. Ponto sem autor nunca é `meu`.
- `confirmacoes` ganhou PK `id` e `usuario_id` nullable (unique `ponto_id`+`usuario_id`; NULLs não colidem); `pontos.autor_id` virou nullable. **Migração (create_all não altera tabela existente)**, rodar no Supabase antes de subir esta versão (compatível com a anterior): `alter table zonari.pontos alter column autor_id drop not null; alter table zonari.confirmacoes drop constraint confirmacoes_pkey; alter table zonari.confirmacoes add column id serial primary key; alter table zonari.confirmacoes alter column usuario_id drop not null; alter table zonari.confirmacoes add constraint uq_confirmacao_ponto_usuario unique (ponto_id, usuario_id);`
- `DELETE /api/casa` apaga só a casa. UI: Perfil tem "Excluir casa" e "Excluir minha conta" (BottomSheet de confirmação; conta pede a senha e depois faz logout).
- Lat/lng exatos da casa [DECIDIDO 2026-11-13]: servem para o mapa mostrar a casa ao próprio morador (`GET /api/casa`) e para derivar o h3 do nível de atenção. Nunca expostos a outros moradores: o círculo recebe só `nivel_casa` em texto (`circulo/aplicacao.py`, `_membro`). Apagados com a casa ou com a conta.

## Círculo de proteção

- Morador gera código de convite (6 caracteres, válido 48 h). Quem entra com o código passa a ser membro mútuo.
- Lista mostra nome e o nível de atenção do hexágono da casa de cada membro, em texto. Nunca lat/lng/h3 da casa.
- Localização ao vivo só chega a quem o morador escolheu (seção abaixo).

## Localização ao vivo no círculo [DECIDIDO 2026-11-11]

- Desligada por padrão. Allowlist por membro: "Todo o círculo" = todos os ids atuais; membro novo não entra sozinho.
- Consentimento explícito antes do primeiro envio. Só a última posição, sem histórico; vale 120 s; vencidas são apagadas nas leituras.
- Envio a cada 20 s só com o app aberto (sem segundo plano). Indicador fixo com "Parar".
- Remover membro do círculo apaga os compartilhamentos nos dois sentidos.
- `GET /api/localizacao/membros` só devolve quem autorizou e ainda é do círculo (autorização no backend).
- Decisão: `docs/engineering/decisions/2026-11-11-localizacao-ao-vivo-no-circulo.md`. Detalhe: `app/backend/zonari_api/localizacao/CLAUDE.md`.

## Endpoints (JSON; autenticados com `Authorization: Bearer <token>` salvo indicação)

| Método e rota | Corpo / query | Resposta |
|---|---|---|
| `GET /api/health` (público) | - | `{"status":"ok"}` |
| `POST /api/auth/registrar` (público) | `{nome, email, senha}` (senha >= 8) | `{token, usuario}` |
| `POST /api/auth/login` (público) | `{email, senha}` | `{token, usuario}` |
| `GET /api/me` | - | `usuario` |
| `DELETE /api/me` | `{senha}` | 204. Exclusão de conta (LGPD): senha errada = 403 (não 401, o front trata 401 como sessão expirada), 5 falhas/15 min = 429 |
| `GET /api/me/resumo` | - | `{relatos, confirmacoes, membros_circulo}` (contagens do próprio usuário: pontos que criou, confirmações que deu, membros no círculo) |
| `GET /api/hexagonos` (público) | - | `[{h3, score, nivel, bos_12m, pontos_ativos, estimado}]` (todos com score > 0; inclui células estimadas) |
| `GET /api/hexagonos/{h3}` (público) | - | `{h3, score, nivel, bos_12m, bos_por_categoria{furto,roubo,contra_pessoa,outros}, bairro, pontos:[ponto], estimado}` (célula res 9 válida sem dados: vazio; 404 célula inválida ou outra resolução) |
| `GET /api/pontos` (público) | `?bbox=minLng,minLat,maxLng,maxLat` | `[ponto]` (ativos, não ocultos) |
| `POST /api/pontos` | `{tipo, descricao?, lat, lng}` | `ponto` (201) |
| `POST /api/pontos/{id}/confirmar` | - | `ponto` (409 se autor ou já confirmou) |
| `POST /api/pontos/{id}/ocultar` (operador) | - | `ponto` (403 se não operador) |
| `POST /api/casa/ocr` | multipart `imagem` (<= 10 MB) | saída de `/comprovantes/ocr` da Visão |
| `POST /api/casa/confirmar` | `{endereco:{logradouro,numero,complemento?,bairro,cidade,uf,cep}, origem}` | `casa` ou 422 `{codigo:"endereco_invalido"|"endereco_nao_localizado", erros}` |
| `POST /api/casa/manual` | `{lat, lng}` | `casa` |
| `GET /api/casa` | - | `casa` ou 404 |
| `DELETE /api/casa` | - | 204 (apaga só a casa, mantém a conta; idempotente) |
| `POST /api/circulo/convite` | - | `{codigo, expira_em}` |
| `POST /api/circulo/entrar` | `{codigo}` | `membro` (404 inválido/expirado, 409 já membro ou próprio) |
| `GET /api/circulo` | - | `[membro]` |
| `DELETE /api/circulo/{usuario_id}` | - | 204 |
| `GET /api/localizacao/compartilhamento` | - | `{membro_ids}` |
| `PUT /api/localizacao/compartilhamento` | `{membro_ids}` (<= 50; substitui o conjunto) | `{membro_ids}` (422 se algum id não é membro do círculo) |
| `PUT /api/localizacao/posicao` | `{lat, lng}` | 204 (409 sem compartilhamento ativo; 429 acima de 20/min) |
| `GET /api/localizacao/membros` | - | `[posicao_ao_vivo]` |
| `GET /api/ia/avisos/{h3}` | - | `{estado, aviso, gerado_em}`: `estado` = `publicado` (com `aviso`), `indisponivel` (aviso não publicável ou modelo fora do ar) ou `sem_dados` (sem relato nem BO; não chama o modelo). 422 h3 malformado, 404 célula inválida, 503 IA sem chave/chave recusada, 429 acima de 60/h por usuário |
| `POST /api/ia/chat` | `{pergunta}` (1 a 500 caracteres) | `{resposta, fontes[], confianca, fora_do_escopo}` (422 pergunta vazia/longa, 503 IA indisponível, 429 acima de 20/15 min por usuário) |

Tipos:
- `usuario` = `{id, nome, email, papel, tem_casa}`
- `ponto` = `{id, tipo, descricao, lat, lng, h3, confirmacoes, confirmado, gravidade, criado_em, expira_em, meu, ja_confirmei}` (+ `agrupado` só na resposta do POST). `GET /api/pontos` aceita token opcional para preencher `meu`/`ja_confirmei` (sem token = false).
- `casa` = `{lat, lng, h3, nivel, score, origem}`
- `membro` = `{usuario_id, nome, nivel_casa, tem_casa}` (`nivel_casa` null se o membro não cadastrou a casa)
- `aviso` = `{resumo, nivel, categorias[], recomendacoes[]}` (só quando `publicavel`; `gerado_em` com fuso)
- `posicao_ao_vivo` = `{usuario_id, nome, lat, lng, atualizada_em}` (só quem autorizou o morador; `atualizada_em` com fuso)

Erros: `{"detail": "<mensagem em PT-BR>"}`; 401 sem token/token inválido.
Datas: o banco guarda UTC sem fuso; a API sempre serializa em ISO 8601 **com fuso** (`...Z` ou `+00:00`), para o navegador converter para o horário local.
