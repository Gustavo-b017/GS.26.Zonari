# Dicionário de dados: Zonari, pipeline de dados

Gerado por `relatorio/dicionario.py` a partir do DuckDB real (`DESCRIBE`, contagens e exemplos); nada vem do plano. Um arquivo DuckDB, um schema por camada. Execução de referência: SSP-SP 2025 (capital) + 150 relatos FICTÍCIOS.

Detalhe por camada: [raw](dicionario_raw.md), [bronze](dicionario_bronze.md), [silver](dicionario_silver.md), [gold](dicionario_gold.md).

## Contagens reais (`qualidade.json`)

| tabela | linhas |
|---|---|
| `bronze.relatos` | 150 |
| `bronze.ssp_bo` | 467.901 |
| `gold.atencao_hexagono` | 9.296 |
| `gold.serie_mensal_hexagono` | 88.864 |
| `raw.ingest_log` | 2 |
| `raw.relatos` | 150 |
| `raw.ssp_bo` | 467.904 |
| `silver.relatos` | 150 |
| `silver.ssp_bo` | 375.712 |

`raw.ingest_log`: JAN-JUN_2025 585.427 lidas / 234.461 da capital; JUL-DEZ_2025 575.705 lidas / 233.443 da capital. Removidos: dedup técnica na bronze = 3 linhas; descartados na silver = 92.189 (flag bloqueante). `bo_id` (delegacia, `num_bo` e `ano_bo` unidos por barra vertical) distintos na bronze: 465.264 BOs em 467.901 linhas; a linha é BO x natureza, então 2.574 BOs aparecem em mais de uma linha (máximo 4).

## Flags de qualidade (`bronze.ssp_bo`, % das linhas)

Bloqueantes (a linha não passa para a silver): `flag_data_ausente`, `flag_data_fora_intervalo`, `flag_coord_ausente`, `flag_coord_zero`, `flag_coord_fora_sp`. `flag_hora_ausente` não bloqueia (período `indefinido`). Relatos: `flag_data_ausente`, `flag_coord_ausente`, `flag_categoria_invalida`, `flag_texto_curto`, todas 0% (relatos gerados limpos).

| flag | % |
|---|---|
| `flag_data_ausente` | 0.0% |
| `flag_data_fora_intervalo` | 0.0% |
| `flag_hora_ausente` | 33.4% |
| `flag_coord_ausente` | 9.39% |
| `flag_coord_zero` | 10.31% |
| `flag_coord_fora_sp` | 0.01% |

## Categorias (`silver.ssp_bo.categoria`)

Regra em `zonari_dados/silver.py`, sobre `natureza_apurada` e `rubrica` sem acento e em minúsculas, na ordem:

| categoria | regra | linhas na silver |
|---|---|---|
| `furto` | natureza ou rubrica começa com `furto` | 234.744 |
| `roubo` | começa com `roubo`, ou natureza começa com `latroc` | 95.682 |
| `contra_pessoa` | natureza em: lesao corporal dolosa, homicidio doloso, tentativa de homicidio, estupro, estupro de vulneravel, extorsao mediante sequestro, lesao corporal seguida de morte | 21.354 |
| `outros` | todo o resto | 23.932 |

Export para a IA Generativa: só `furto`, `roubo` e `outro` (`contra_pessoa` e `outros` viram `outro`).

Períodos (`silver.ssp_bo.periodo`): indefinido 113.883, madrugada 41.937, manha 60.373, noite 86.025, tarde 73.494.

## Regra do `nivel_atencao` (`gold.atencao_hexagono`)

`indice_atencao = bos_90d + relatos_90d`, janelas relativas à maior `data_ocorrencia` da silver (não a hoje). Nível:

- `baixo` se `indice_atencao = 0`, ou se `percent_rank` do índice < 0,5;
- `moderado` se `percent_rank` >= 0,5 e < 0,9;
- `elevado` se `percent_rank` >= 0,9 (top 10%).

| nível | hexágonos | faixa do índice |
|---|---|---|
| `baixo` | 4.914 | 0 a 5 |
| `moderado` | 3.484 | 6 a 18 |
| `elevado` | 898 | 19 a 317 |

O nível é relativo (quantil), não absoluto: indica onde há mais registros, não prevê crime.

## LGPD por coluna

`LOGRADOURO` e `NUMERO_LOGRADOURO` não existem em nenhuma tabela. `latitude`/`longitude` existem só em `raw.*` (texto) e `bronze.*`; da silver em diante só `h3_r9`. `bairro` é rótulo de região. Os relatos são fictícios, sem dado pessoal.
