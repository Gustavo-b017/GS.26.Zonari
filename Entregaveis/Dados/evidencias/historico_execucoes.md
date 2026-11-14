# Histórico de execuções (até 2026-11-10)

Resumo dos runs anteriores à execução vigente (`ssp_todos_7` foi a de 10/11, com 8 tasks; o `ssp_todos_8` repetiu a cadeia com 9 tasks e baixou os xlsx de novo em 14/11) (`execucao_2026-11-14.md`). Todos no container `dados-airflow-1` (Airflow 2.10.5, duckdb 1.1.3, pandas 2.1.4). Foram feitos com versões anteriores do código; os prints desses runs foram substituídos pelos da execução vigente.

## Runs

| run | dado | resultado | o que mostrou |
|---|---|---|---|
| `amostra_1` | amostra, 2025 | 8 tasks success, 45 s | pipeline completo sem rede |
| `ssp_2025_1` | SSP real, só 2025 | success, 143 s | download de 196 MB (48 s) e `raw_ssp` com 49 s; pico de 3,5 GiB |
| `ssp_2025_2` | SSP real, só 2025 | success, 242 s | cache válido (`extrair` 3,6 s); mesmas contagens do run 1, camadas recriadas e não acumuladas |
| `ssp_todos_1` | SSP real, todos os anos | falhou em `extrair` | o portal derrubou a conexão (`SSL: UNEXPECTED_EOF_WHILE_READING`); correção: um só acesso ao índice e retry no download |
| `ssp_todos_2` e `_3` | todos os anos (2022 a 2026) | success, 289 s | raw com 2.263.870 linhas da capital (inclui BO sem coordenada); `_3` repetiu as contagens com cache |
| `ssp_todos_4` | todos os anos | success, 368 s | BO sem localização passou a ser descartado na raw: raw 1.833.941 |
| `ssp_todos_5` e `_6` | todos os anos | success, 633 s e 304 s | banco recriado a cada run: contagens iguais e DuckDB estável (227 e 225 MB) |
| `ssp_todos_8` e `_9` | todos os anos | success, 370 s e 268 s | `_8` baixou os xlsx de novo; `_9` (SSP voltou ao ar em 14/11) gerou a semente de 9.297 hexágonos, ainda com as colunas depois removidas por redundância |

Contagens do último run do histórico (`ssp_todos_6`, comparadas com a execução vigente em `execucao_2026-11-14.md`): `raw.ssp_bo` 1.833.941; `bronze.ssp_bo` 1.833.919; `silver.ssp_bo` 1.833.301; `gold.atencao_hexagono` 10.100; `gold.serie_mensal_hexagono` 575.700; `gold.atencao_trimestral_hexagono` 191.900; relatos 150 em cada camada; níveis de atenção baixo 5.600, moderado 3.509, elevado 991. Nesse run `relatos_90d` era 0 em todos os hexágonos (os relatos eram de 2025, fora da janela de 90 dias até 2026-09-30) e a dedup de negócio ainda ficava na bronze.

## Decisões que nasceram dos runs

- **`bo_id` com ano inteiro** (`ssp_2025_2`): o Excel entrega `2025.0`; a bronze converte para inteiro e `bo_id` = `nome_delegacia|num_bo|ano_bo`. A linha é BO x natureza, então o `bo_id` repete entre as naturezas do BO (no run de 2025: 467.901 linhas, 465.264 BOs, 2.574 BOs com mais de uma linha, máximo 4); nada foi apagado.
- **Descarte sem localização na raw** (`ssp_todos_4`): a bronze carregava 430.539 linhas que a silver descartava. Silver e gold ficaram idênticas (1.833.301 e as três tabelas gold); `raw.ssp_bo` caiu de 2.263.870 para 1.833.941 e a bronze de 2.263.840 para 1.833.919. O DuckDB não encolheu (380 MB para 393 MB): ele não devolve os blocos livres de `CREATE OR REPLACE`. Copiado para um arquivo novo, o dado útil ocupava 195 MB.
- **Banco recriado a cada run** (`ssp_todos_5` e `_6`): a `raw_ssp` chama `config.recriar_db()` (apaga `.duckdb` e `.wal`) porque o arquivo só crescia (380 e depois 393 MB). O teste de idempotência confere também o tamanho. Pico de memória medido com `docker stats`: 4,79 GiB (run 5) e 4,51 GiB (run 6), linha de base de 1,8 GiB. No run 5 uma aba do `raw_ssp` ficou parada por cerca de 5 minutos (uma aba normal levava cerca de 27 s); a causa não foi isolada e não se repetiu.
- **Flags de coordenada removidas da bronze**: `flag_coord_ausente`, `flag_coord_zero` e `flag_coord_fora_sp` sempre dariam 0 depois do descarte na raw.

## Layouts encontrados e tratamento

| diferença | anos | tratamento |
|---|---|---|
| município em `CIDADE` (não `NOME_MUNICIPIO`) | 2022 | `ALIAS` em `raw.py` |
| período em `DESCR_PERIODO` (não `DESC_PERIODO`) | 2022 | `ALIAS` |
| texto preenchido com espaços à direita (`S.PAULO      `) | 2022 (e linhas soltas de 2023) | `strip` em toda célula; sem isso o filtro da capital perdia linhas |
| aba de dicionário `Campos da Tabela_SPDADOS` (caixa diferente de `CAMPOS_...`) | 2026 | comparação sem caixa |
| data como texto `NULL` (2.945 linhas em 2022, 527 em 2023, 2 em 2025) ou digitação inválida (`1202/04/08`) | 2022, 2023, 2025 | `flag_data_ausente`, bloqueante na silver |
| 29 colunas (30 em 2025 e 2026); `DATA_COMUNICACAO_BO` vs `DATA_REGISTRO`; `DESCR_TIPOLOCAL` só de 2025 em diante | todos | colunas não usadas por nenhuma camada, fora da leitura |

Capital: `S.PAULO` em todos os anos (existe `PAULO DE FARIA`). Abas por semestre (`JAN-JUN`, `JUL-DEZ`) em todos. Nenhuma aba foi ignorada.
