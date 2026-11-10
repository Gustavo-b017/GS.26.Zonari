# Dicionário de dados: camada bronze

Voltar: [índice](dicionario_de_dados.md).


Tipagem, flags de qualidade (sinalizam, não resolvem) e dedup técnica. Única camada com latitude e longitude.

### `bronze.relatos`

Linhas na execução real: **150**. Grão e chave: 1 relato único. Chave: `relato_id`.

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `relato_id` | VARCHAR | Id do relato | Dedup por `relato_id` (menor `_row_id`). | rel-0008 |
| `bairro` | VARCHAR | Bairro | Herdado. | BOM RETIRO |
| `categoria` | VARCHAR | Categoria | Válidos: furto, roubo, golpe digital, iluminação, perturbação, outro. | furto |
| `texto` | VARCHAR | Texto do relato | Herdado. | Grupo do bairro alerta sobre golpe |
| `data_relato` | DATE | Data tipada | `try_cast(data AS DATE)`. | 2025-11-16 |
| `confirmacoes` | INTEGER | Confirmações | `try_cast` para INTEGER; nulo vira 0. | 3 |
| `latitude` | DOUBLE | Latitude | DOUBLE. | -23.5 (arredondado) |
| `longitude` | DOUBLE | Longitude | DOUBLE. | -46.6 (arredondado) |
| `flag_data_ausente` | BOOLEAN | Data inválida | Bloqueante na silver. | False |
| `flag_coord_ausente` | BOOLEAN | Coordenada nula | Bloqueante. | False |
| `flag_categoria_invalida` | BOOLEAN | Categoria fora do vocabulário | Bloqueante. | False |
| `flag_texto_curto` | BOOLEAN | Texto nulo ou com menos de 10 caracteres | Bloqueante. | False |
| `_source_file` | VARCHAR | Arquivo de origem da linha | Nome do xlsx (SSP) ou csv (relatos). | relatos_ficticios.csv |
| `_ingested_at` | TIMESTAMP | Momento da ingestão na raw | `datetime.now()` do lote. | 2026-11-10 11:41:43.204274 |
| `_row_id` | BIGINT | Identificador sequencial da linha na raw | Chave técnica; liga bronze e raw e o H3 na silver. | 7 |

### `bronze.ssp_bo`

Linhas na execução real: **2.263.840**. Grão e chave: Linha = BO x natureza (dedup técnica por num_bo, ano, rubrica, natureza, data, hora, lat, lon). Chave: `_row_id`; `bo_id` identifica o BO e repete quando ele tem mais de uma natureza.

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `bo_id` | VARCHAR | `nome_delegacia`, `num_bo` e `ano_bo` unidos por barra vertical | Identifica o BO (ano inteiro, sem `.0`; no exemplo a barra vertical aparece como ¦). Não é único por linha: a linha é BO x natureza, então um BO com mais de uma natureza repete o `bo_id`. | DEL.POL.S.CAETANO DO SUL¦89.0¦2022 |
| `nome_delegacia` | VARCHAR | Delegacia de registro | Herdado da raw. | DEL.POL.S.CAETANO DO SUL |
| `num_bo` | VARCHAR | Número do boletim | Herdado da raw (repete no mesmo BO com mais de uma natureza). | 12.0 |
| `ano_bo` | INTEGER | Ano do boletim | `CAST(CAST(ano_bo AS DOUBLE) AS INTEGER)`: trata `2025.0` e `2025`. | 2022 |
| `nome_municipio` | VARCHAR | Município | Herdado da raw. | S.PAULO |
| `bairro` | VARCHAR | Bairro | Herdado. | SE |
| `desc_periodo` | VARCHAR | Período da SSP | Herdado. | A NOITE |
| `rubrica` | VARCHAR | Rubrica | Herdado. | Furto (art. 155) |
| `natureza_apurada` | VARCHAR | Natureza apurada | Herdado. | FURTO - OUTROS |
| `data_ocorrencia` | DATE | Data tipada | `try_cast` ISO ou, se numérico entre 1 e 80000, `1899-12-30 + serial`. | 2022-01-02 |
| `hora_ocorrencia` | TIME | Hora tipada | `try_cast` ISO ou fração do dia x 86400 s. | 21:23:00 |
| `latitude` | DOUBLE | Latitude numérica | `try_cast(... AS DOUBLE)`. Última camada com coordenada. | -23.5 (arredondado) |
| `longitude` | DOUBLE | Longitude numérica | Idem. | -46.6 (arredondado) |
| `flag_data_ausente` | BOOLEAN | BO sem data utilizável | `data_ocorrencia IS NULL` (ISO ou serial Excel inválido). Bloqueante na silver. | False |
| `flag_data_fora_intervalo` | BOOLEAN | Data fora de 2000-01-01..hoje | Bloqueante na silver. | False |
| `flag_hora_ausente` | BOOLEAN | BO sem hora utilizável | Não bloqueia: vira período `indefinido` na silver. | False |
| `flag_coord_ausente` | BOOLEAN | Latitude ou longitude nula | Texto `NULL`/vazio vira nulo no `try_cast`. Bloqueante. | False |
| `flag_coord_zero` | BOOLEAN | Latitude ou longitude igual a 0 | Bloqueante. | False |
| `flag_coord_fora_sp` | BOOLEAN | Coordenada fora da caixa de São Paulo | lat -24,1..-23,3 e lon -46,9..-46,3. Bloqueante. | False |
| `_source_file` | VARCHAR | Arquivo de origem da linha | Nome do xlsx (SSP) ou csv (relatos). | SPDadosCriminais_2022.xlsx |
| `_ingested_at` | TIMESTAMP | Momento da ingestão na raw | `datetime.now()` do lote. | 2026-11-10 11:38:24.586730 |
| `_row_id` | BIGINT | Identificador sequencial da linha na raw | Chave técnica; liga bronze e raw e o H3 na silver. | 7 |
