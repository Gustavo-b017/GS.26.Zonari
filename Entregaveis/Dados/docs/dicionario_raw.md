# Dicionário de dados: camada raw

Voltar: [índice](dicionario_de_dados.md).


Dado como veio da fonte: tudo VARCHAR mais linhagem. Só a capital (`NOME_MUNICIPIO = 'S.PAULO'`). `LOGRADOURO` e `NUMERO_LOGRADOURO` nunca são lidos.

### `raw.ingest_log`

Linhas na execução real: **10**. Grão e chave: 1 linha por (arquivo, aba) lida. Chave: (`arquivo`, `aba`).

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `arquivo` | VARCHAR | Arquivo xlsx lido | Nome do arquivo. | SPDadosCriminais_2025.xlsx |
| `aba` | VARCHAR | Aba da planilha | Uma por semestre; abas `CAMPOS*` (dicionário de campos) não são lidas. | JUL-DEZ_2025 |
| `linhas_lidas` | BIGINT | Linhas da aba (estado todo) | Contador do laço de leitura. | 575705 |
| `linhas_capital` | BIGINT | Linhas com `S.PAULO` | Contador do filtro (valor sem espaços nas pontas), antes do descarte por localização. | 233443 |
| `linhas_sem_localizacao` | BIGINT | Linhas da capital descartadas por falta de localização | Lat/lon nulos, `NULL`, zero, não numéricos ou fora da caixa de SP (`raw.localizado`). Não entram em nenhuma tabela; a soma de `linhas_capital - linhas_sem_localizacao` é `count(raw.ssp_bo)`. | 44927 |
| `status` | VARCHAR | `ok` ou `ignorada` | `ignorada` = aba sem alguma coluna essencial, não harmonizável. | ok |
| `motivo` | VARCHAR | Por que a aba foi ignorada | Colunas essenciais ausentes; nulo quando `ok`. | - |

### `raw.relatos`

Linhas na execução real: **150**. Grão e chave: 1 relato do CSV. Chave: `relato_id` (a raw não deduplica).

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `relato_id` | VARCHAR | Id do relato | CSV fictício. | rel-0008 |
| `bairro` | VARCHAR | Bairro do relato | CSV. | CONSOLACAO |
| `latitude` | VARCHAR | Latitude (texto) | CSV, centro do hexágono com ruído de cerca de 40 m. | -23.556418 |
| `longitude` | VARCHAR | Longitude (texto) | CSV. | -46.656168 |
| `categoria` | VARCHAR | Categoria do relato | CSV. | furto |
| `data` | VARCHAR | Data do relato (texto) | CSV, ISO. | 2026-09-30 |
| `texto` | VARCHAR | Texto livre fictício | CSV, sem dado pessoal. | Grupo do bairro alerta sobre golpe |
| `confirmacoes` | VARCHAR | Confirmações de outros moradores (texto) | CSV. | 7 |
| `_source_file` | VARCHAR | Arquivo de origem da linha | Nome do xlsx (SSP) ou csv (relatos). | relatos_ficticios.csv |
| `_ingested_at` | TIMESTAMP | Momento da ingestão na raw | `datetime.now()` do lote. | 2026-11-14 15:29:01.647973 |
| `_row_id` | BIGINT | Identificador sequencial da linha na raw | Chave técnica; liga bronze e raw e o H3 na silver. | 7 |

### `raw.ssp_bo`

Linhas na execução real: **1.833.941**. Grão e chave: 1 linha da planilha SSP da capital com localização utilizável (sem unicidade garantida). Chave técnica: `_row_id`.

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `nome_delegacia` | VARCHAR | Delegacia de registro | `NOME_DELEGACIA`; entra no `bo_id`. Não é dado pessoal. | DEL.POL.S.CAETANO DO SUL |
| `nome_municipio` | VARCHAR | Município do BO | `NOME_MUNICIPIO` (`CIDADE` em 2022); só `S.PAULO` (igualdade exata, sem espaços nas pontas) é gravado. | S.PAULO |
| `num_bo` | VARCHAR | Número do boletim | `NUM_BO`, texto. | 12.0 |
| `ano_bo` | VARCHAR | Ano do boletim | `ANO_BO`, texto; o Excel entrega número (ex.: `2025.0`), a bronze converte para inteiro. | 2022.0 |
| `data_ocorrencia_bo` | VARCHAR | Data da ocorrência como veio | `DATA_OCORRENCIA_BO`: ISO ou serial do Excel. | 2022-01-08 |
| `hora_ocorrencia_bo` | VARCHAR | Hora da ocorrência como veio | `HORA_OCORRENCIA_BO`: ISO ou fração do dia. | 17:00:00 |
| `desc_periodo` | VARCHAR | Período informado pela SSP | `DESC_PERIODO` (`DESCR_PERIODO` em 2022). Opcional; só entra no perfil da raw (a silver deriva o período da hora). | DE MADRUGADA |
| `bairro` | VARCHAR | Bairro | `BAIRRO`. | SE |
| `latitude` | VARCHAR | Latitude como texto | `LATITUDE`. Só existe até a bronze. | -23.5419052519999 |
| `longitude` | VARCHAR | Longitude como texto | `LONGITUDE`. Só existe até a bronze. | -46.630120588 |
| `rubrica` | VARCHAR | Rubrica (tipo legal) | `RUBRICA`. | Furto (art. 155) |
| `natureza_apurada` | VARCHAR | Natureza apurada | `NATUREZA_APURADA`. | FURTO - OUTROS |
| `_source_file` | VARCHAR | Arquivo de origem da linha | Nome do xlsx (SSP) ou csv (relatos). | SPDadosCriminais_2022.xlsx |
| `_ingested_at` | TIMESTAMP | Momento da ingestão na raw | `datetime.now()` do lote. | 2026-11-14 15:25:30.206721 |
| `_row_id` | BIGINT | Identificador sequencial da linha na raw | Chave técnica; liga bronze e raw e o H3 na silver. | 7 |
