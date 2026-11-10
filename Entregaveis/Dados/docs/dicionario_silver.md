# Dicionário de dados: camada silver

Voltar: [índice](dicionario_de_dados.md).


Dado confiável: dedup de negócio, sem linhas com flag bloqueante (data), sem coordenada, com categoria, período e célula H3 res 9.

### `silver.relatos`

Linhas na execução real: **150**. Grão e chave: 1 relato válido. Chave: `relato_id`.

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `relato_id` | VARCHAR | Id do relato | Da bronze. | rel-0008 |
| `data_relato` | DATE | Data | Da bronze. | 2025-10-20 |
| `ano_mes` | VARCHAR | Mês | `%Y-%m`. | 2025-10 |
| `categoria` | VARCHAR | Categoria do relato (vocabulário próprio) | Da bronze. | furto |
| `bairro` | VARCHAR | Bairro em maiúsculas | `upper`. | BARRA FUNDA |
| `texto` | VARCHAR | Texto fictício | Da bronze. | Pessoas relatam furto de objetos e |
| `confirmacoes` | INTEGER | Confirmações | Da bronze. | 0 |
| `h3_r9` | VARCHAR | Célula H3 res 9 | Calculada da coordenada, que é descartada. | 89a81005317ffff |

### `silver.ssp_bo`

Linhas na execução real: **1.833.297**. Grão e chave: Mesmo grão da bronze, com dedup de negócio (mesma delegacia, num_bo, ano, rubrica, natureza em mais de um arquivo: só o mais recente) e só linhas sem flag bloqueante (data). Sem coordenada e sem `_row_id`.

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `bo_id` | VARCHAR | `nome_delegacia`, `num_bo` e `ano_bo` unidos por barra vertical | Da bronze; repete quando o BO tem mais de uma natureza (linha = BO x natureza). | ASS POL CIVIL MIN PUB SP¦DW1478¦2025 |
| `data_ocorrencia` | DATE | Data da ocorrência | Da bronze (flags bloqueantes = falso). | 2000-03-17 |
| `ano_mes` | VARCHAR | Mês de referência | `strftime(data_ocorrencia, '%Y-%m')`. | 2000-03 |
| `periodo` | VARCHAR | Período do dia | hora < 6 madrugada; < 12 manha; < 18 tarde; senão noite; hora nula = indefinido. | indefinido |
| `categoria` | VARCHAR | Categoria do Zonari | Mapeamento por natureza/rubrica (seção Categorias). | contra_pessoa |
| `bairro` | VARCHAR | Bairro em maiúsculas | `upper(bairro)`; só rótulo de região. | - |
| `h3_r9` | VARCHAR | Célula H3 resolução 9 | `h3.latlng_to_cell(lat, lon, 9)` na silver; coordenada descartada. | 89a81000003ffff |
