# Dicionário de dados: camada raw

Voltar: [índice](dicionario_de_dados.md).


Dado como veio da fonte: tudo VARCHAR mais linhagem. Só a capital (`NOME_MUNICIPIO = 'S.PAULO'`). `LOGRADOURO` e `NUMERO_LOGRADOURO` nunca são lidos.

### `raw.ingest_log`

Linhas na execução real: **2**. Grão e chave: 1 linha por (arquivo, aba) lida. Chave: (`arquivo`, `aba`).

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `arquivo` | VARCHAR | Arquivo xlsx lido | Nome do arquivo. | - |
| `aba` | VARCHAR | Aba da planilha | Uma por semestre; abas `CAMPOS*` são ignoradas. | - |
| `linhas_lidas` | BIGINT | Linhas da aba (estado todo) | Contador do laço de leitura. | - |
| `linhas_capital` | BIGINT | Linhas com `S.PAULO` | Contador do filtro; a soma é `count(raw.ssp_bo)`. | - |

### `raw.relatos`

Linhas na execução real: **150**. Grão e chave: 1 relato do CSV. Chave: `relato_id` (a raw não deduplica).

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `relato_id` | VARCHAR | Id do relato | CSV fictício. | rel-0008 |
| `bairro` | VARCHAR | Bairro do relato | CSV. | BOM RETIRO |
| `latitude` | VARCHAR | Latitude (texto) | CSV, coordenada aproximada do bairro. | -23.529488 |
| `longitude` | VARCHAR | Longitude (texto) | CSV. | -46.633142 |
| `categoria` | VARCHAR | Categoria do relato | CSV. | furto |
| `data` | VARCHAR | Data do relato (texto) | CSV, ISO. | 2025-11-16 |
| `texto` | VARCHAR | Texto livre fictício | CSV, sem dado pessoal. | Grupo do bairro alerta sobre golpe |
| `confirmacoes` | VARCHAR | Confirmações de outros moradores (texto) | CSV. | 3 |
| `_source_file` | VARCHAR | Arquivo de origem da linha | Nome do xlsx (SSP) ou csv (relatos). | relatos_ficticios.csv |
| `_ingested_at` | TIMESTAMP | Momento da ingestão na raw | `datetime.now()` do lote. | 2026-11-10 10:30:53.012380 |
| `_row_id` | BIGINT | Identificador sequencial da linha na raw | Chave técnica; liga bronze e raw e o H3 na silver. | 7 |

### `raw.ssp_bo`

Linhas na execução real: **467.904**. Grão e chave: 1 linha da planilha SSP da capital (sem unicidade garantida). Chave técnica: `_row_id`.

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `nome_delegacia` | VARCHAR | Delegacia de registro | `NOME_DELEGACIA`; entra no `bo_id`. Não é dado pessoal. | DEL.POL.METROPOLITANO |
| `nome_municipio` | VARCHAR | Município do BO | `NOME_MUNICIPIO`; só `S.PAULO` (igualdade exata) é gravado. | S.PAULO |
| `num_bo` | VARCHAR | Número do boletim | `NUM_BO`, texto. | AD2571 |
| `ano_bo` | VARCHAR | Ano do boletim | `ANO_BO`, texto; o Excel entrega número (ex.: `2025.0`), a bronze converte para inteiro. | 2025.0 |
| `data_ocorrencia_bo` | VARCHAR | Data da ocorrência como veio | `DATA_OCORRENCIA_BO`: ISO ou serial do Excel. | 2025-01-03 |
| `hora_ocorrencia_bo` | VARCHAR | Hora da ocorrência como veio | `HORA_OCORRENCIA_BO`: ISO ou fração do dia. | 01:37:00 |
| `desc_periodo` | VARCHAR | Período informado pela SSP | `DESC_PERIODO`. | NULL |
| `descr_tipolocal` | VARCHAR | Tipo de local | `DESCR_TIPOLOCAL`. | Outros |
| `bairro` | VARCHAR | Bairro | `BAIRRO`. | LIBERDADE |
| `latitude` | VARCHAR | Latitude como texto | `LATITUDE`. Só existe até a bronze. | 0.0 |
| `longitude` | VARCHAR | Longitude como texto | `LONGITUDE`. Só existe até a bronze. | 0.0 |
| `rubrica` | VARCHAR | Rubrica (tipo legal) | `RUBRICA`. | Furto (art. 155) |
| `descr_conduta` | VARCHAR | Conduta | `DESCR_CONDUTA`. | Transeunte |
| `natureza_apurada` | VARCHAR | Natureza apurada | `NATUREZA_APURADA`. | FURTO - OUTROS |
| `_source_file` | VARCHAR | Arquivo de origem da linha | Nome do xlsx (SSP) ou csv (relatos). | SPDadosCriminais_2025.xlsx |
| `_ingested_at` | TIMESTAMP | Momento da ingestão na raw | `datetime.now()` do lote. | 2026-11-10 10:29:55.343354 |
| `_row_id` | BIGINT | Identificador sequencial da linha na raw | Chave técnica; liga bronze e raw e o H3 na silver. | 7 |
