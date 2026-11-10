# Dicionário de dados: camada bronze

Voltar: [índice](dicionario_de_dados.md).


Tipagem, flags de qualidade (sinalizam, não resolvem) e dedup técnica (linha idêntica). Única camada com latitude e longitude.

### `bronze.relatos`

Linhas na execução real: **150**. Grão e chave: 1 relato único. Chave: `relato_id`.

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `relato_id` | VARCHAR | Id do relato | Dedup por `relato_id` (menor `_row_id`). | rel-0008 |
| `bairro` | VARCHAR | Bairro | Herdado. | CONSOLACAO |
| `categoria` | VARCHAR | Categoria | Válidos: furto, roubo, golpe digital, iluminação, perturbação, outro. | furto |
| `texto` | VARCHAR | Texto do relato | Herdado. | Grupo do bairro alerta sobre golpe |
| `data_relato` | DATE | Data tipada | `try_cast(data AS DATE)`. | 2026-09-30 |
| `confirmacoes` | INTEGER | Confirmações | `try_cast` para INTEGER; nulo vira 0. | 7 |
| `latitude` | DOUBLE | Latitude | DOUBLE. | -23.6 (arredondado) |
| `longitude` | DOUBLE | Longitude | DOUBLE. | -46.7 (arredondado) |
| `flag_data_ausente` | BOOLEAN | Data inválida | Bloqueante na silver. | False |
| `flag_coord_ausente` | BOOLEAN | Coordenada nula | Bloqueante. | False |
| `flag_categoria_invalida` | BOOLEAN | Categoria fora do vocabulário | Bloqueante. | False |
| `flag_texto_curto` | BOOLEAN | Texto nulo ou com menos de 10 caracteres | Bloqueante. | False |
| `_source_file` | VARCHAR | Arquivo de origem da linha | Nome do xlsx (SSP) ou csv (relatos). | relatos_ficticios.csv |
| `_ingested_at` | TIMESTAMP | Momento da ingestão na raw | `datetime.now()` do lote. | 2026-11-10 13:03:31.924793 |
| `_row_id` | BIGINT | Identificador sequencial da linha na raw | Chave técnica; liga bronze e raw e o H3 na silver. | 7 |

### `bronze.ssp_bo`

Linhas na execução real: **1.833.922**. Grão e chave: Linha = BO x natureza (dedup técnica: linha idêntica em delegacia, num_bo, ano, rubrica, natureza, data, hora, lat, lon). Chave: `_row_id`; `bo_id` identifica o BO e repete quando ele tem mais de uma natureza.

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `bo_id` | VARCHAR | `nome_delegacia`, `num_bo` e `ano_bo` unidos por barra vertical | Identifica o BO (ano inteiro, sem `.0`; no exemplo a barra vertical aparece como ¦). Não é único por linha: a linha é BO x natureza, então um BO com mais de uma natureza repete o `bo_id`. | DEL.POL.S.CAETANO DO SUL¦89.0¦2022 |
| `nome_delegacia` | VARCHAR | Delegacia de registro | Herdado da raw. | DEL.POL.S.CAETANO DO SUL |
| `num_bo` | VARCHAR | Número do boletim | Herdado da raw (repete no mesmo BO com mais de uma natureza). | 12.0 |
| `ano_bo` | INTEGER | Ano do boletim | `CAST(CAST(ano_bo AS DOUBLE) AS INTEGER)`: trata `2025.0` e `2025`. | 2022 |
| `bairro` | VARCHAR | Bairro | Herdado. | SE |
| `rubrica` | VARCHAR | Rubrica | Herdado. | Furto (art. 155) |
| `natureza_apurada` | VARCHAR | Natureza apurada | Herdado. | FURTO - OUTROS |
| `data_ocorrencia` | DATE | Data tipada | `try_cast` ISO ou, se numérico entre 1 e 80000, `1899-12-30 + serial`. | 2022-01-08 |
| `hora_ocorrencia` | TIME | Hora tipada | `try_cast` ISO ou fração do dia x 86400 s. | 21:23:00 |
| `latitude` | DOUBLE | Latitude numérica | `try_cast(... AS DOUBLE)`. Última camada com coordenada. | -23.5 (arredondado) |
| `longitude` | DOUBLE | Longitude numérica | Idem. | -46.6 (arredondado) |
| `flag_data_ausente` | BOOLEAN | BO sem data utilizável | `data_ocorrencia IS NULL` (ISO ou serial Excel inválido). Bloqueante na silver. | False |
| `flag_data_fora_intervalo` | BOOLEAN | Data antes de 2000-01-01 ou depois do fim do ano do arquivo | Fato não pode ser posterior ao registro (a planilha é por ano de registro); não depende do dia da execução. Bloqueante na silver. | False |
| `flag_hora_ausente` | BOOLEAN | BO sem hora utilizável | Não bloqueia: vira período `indefinido` na silver. | False |
| `_source_file` | VARCHAR | Arquivo de origem da linha | Nome do xlsx (SSP) ou csv (relatos). | SPDadosCriminais_2022.xlsx |
| `_ingested_at` | TIMESTAMP | Momento da ingestão na raw | `datetime.now()` do lote. | 2026-11-10 12:55:01.090337 |
| `_row_id` | BIGINT | Identificador sequencial da linha na raw | Chave técnica; liga bronze e raw e o H3 na silver. | 7 |
