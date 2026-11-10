# Dicionário de dados: Zonari, pipeline de dados

Gerado por `relatorio/dicionario.py` a partir do DuckDB real (`DESCRIBE`, contagens e exemplos); nada vem do plano. Um arquivo DuckDB, um schema por camada. Execução de referência: SSP-SP, todos os anos do índice (capital) + 150 relatos FICTÍCIOS.

Detalhe por camada: [raw](dicionario_raw.md), [bronze](dicionario_bronze.md), [silver](dicionario_silver.md), [gold](dicionario_gold.md).

## Contagens reais (`qualidade.json`)

| tabela | linhas |
|---|---|
| `bronze.relatos` | 150 |
| `bronze.ssp_bo` | 2.263.840 |
| `gold.atencao_hexagono` | 10.100 |
| `gold.atencao_trimestral_hexagono` | 191.900 |
| `gold.serie_mensal_hexagono` | 575.700 |
| `raw.ingest_log` | 10 |
| `raw.relatos` | 150 |
| `raw.ssp_bo` | 2.263.870 |
| `silver.relatos` | 150 |
| `silver.ssp_bo` | 1.833.301 |

`raw.ingest_log`: 2022/JAN-JUN 583.999 lidas / 236.177 da capital; 2022/JUL-DEZ 613.974 lidas / 250.687 da capital; 2023/JAN-JUN 618.397 lidas / 249.354 da capital; 2023/JUL-DEZ 623.514 lidas / 252.145 da capital; 2024/JAN-JUN 592.391 lidas / 237.639 da capital; 2024/JUL-DEZ 599.423 lidas / 239.274 da capital; 2025/JAN-JUN 585.427 lidas / 234.461 da capital; 2025/JUL-DEZ 575.705 lidas / 233.443 da capital; 2026/JAN-JUN 555.404 lidas / 223.712 da capital; 2026/JUL-DEZ 259.496 lidas / 106.978 da capital. Removidos: dedup técnica na bronze = 30 linhas; descartados na silver = 430.539 (flag bloqueante). `bo_id` (delegacia, `num_bo` e `ano_bo` unidos por barra vertical) distintos na bronze: 2.253.266 BOs em 2.263.840 linhas; a linha é BO x natureza, então 10.304 BOs aparecem em mais de uma linha (máximo 4).

## Cobertura temporal e deduplicação entre anos

`silver.ssp_bo.data_ocorrencia`: de 2000-01-27 a 2026-09-30 (data do fato, não do registro; BO registrado depois traz fato antigo). Linhas na silver por ano do fato: 2000 = 28, 2001 = 20, 2002 = 144, 2003 = 62, 2004 = 47, 2005 = 27, 2006 = 28, 2007 = 25, 2008 = 16, 2009 = 25, 2010 = 25, 2011 = 105, 2012 = 156, 2013 = 148, 2014 = 264, 2015 = 261, 2016 = 130, 2017 = 68, 2018 = 119, 2019 = 219, 2020 = 1.088, 2021 = 5.629, 2022 = 385.390, 2023 = 402.329, 2024 = 381.607, 2025 = 374.377, 2026 = 280.964. A série mensal da gold começa em jan do ano do arquivo mais antigo; fato anterior a isso fica fora da linha do tempo (mas conta em `atencao_hexagono`).

Layouts entre anos (harmonizados em `raw.py`, mapa `ALIAS`): 2022 usa `CIDADE` e `DESCR_PERIODO`; 2023 em diante usa `NOME_MUNICIPIO` e `DESC_PERIODO`; `DESCR_TIPOLOCAL` só existe de 2025 em diante (antes, `DESCR_SUBTIPOLOCAL`); 2022 vem com texto preenchido com espaços à direita (removidos). Aba sem coluna essencial é ignorada e registrada em `raw.ingest_log` (`status`, `motivo`).

Dedup entre anos (bronze, BO x natureza): linha idêntica (delegacia, `num_bo`, `ano_bo`, rubrica, natureza, data, hora, lat, lon) fica uma, a do arquivo mais recente; o mesmo (delegacia, `num_bo`, `ano_bo`, rubrica, natureza) em mais de um arquivo fica só no arquivo mais recente (versão atualizada do BO); repetições dentro de um mesmo arquivo continuam.

## Flags de qualidade (`bronze.ssp_bo`, % das linhas)

Bloqueantes (a linha não passa para a silver): `flag_data_ausente`, `flag_data_fora_intervalo`, `flag_coord_ausente`, `flag_coord_zero`, `flag_coord_fora_sp`. `flag_hora_ausente` não bloqueia (período `indefinido`). Relatos: `flag_data_ausente`, `flag_coord_ausente`, `flag_categoria_invalida`, `flag_texto_curto`, todas 0% (relatos gerados limpos).

| flag | % |
|---|---|
| `flag_data_ausente` | 0.15% |
| `flag_data_fora_intervalo` | 0.01% |
| `flag_hora_ausente` | 34.14% |
| `flag_coord_ausente` | 9.94% |
| `flag_coord_zero` | 8.89% |
| `flag_coord_fora_sp` | 0.16% |

## Categorias (`silver.ssp_bo.categoria`)

Regra em `zonari_dados/silver.py`, sobre `natureza_apurada` e `rubrica` sem acento e em minúsculas, na ordem:

| categoria | regra | linhas na silver |
|---|---|---|
| `furto` | natureza ou rubrica começa com `furto` | 1.098.378 |
| `roubo` | começa com `roubo`, ou natureza começa com `latroc` | 545.906 |
| `contra_pessoa` | natureza em: lesao corporal dolosa, homicidio doloso, tentativa de homicidio, estupro, estupro de vulneravel, extorsao mediante sequestro, lesao corporal seguida de morte | 93.015 |
| `outros` | todo o resto | 96.002 |

Export para a IA Generativa: só `furto`, `roubo` e `outro` (`contra_pessoa` e `outros` viram `outro`).

Períodos (`silver.ssp_bo.periodo`): indefinido 577.049, madrugada 199.944, manha 289.288, noite 425.819, tarde 341.201.

## Regra do `nivel_atencao` (`gold.atencao_hexagono`)

`indice_atencao = bos_90d + relatos_90d`, janelas relativas à maior `data_ocorrencia` da silver (não a hoje). Nível:

- `baixo` se `indice_atencao = 0`, ou se `percent_rank` do índice < 0,5;
- `moderado` se `percent_rank` >= 0,5 e < 0,9;
- `elevado` se `percent_rank` >= 0,9 (top 10%).

| nível | hexágonos | faixa do índice |
|---|---|---|
| `baixo` | 5.600 | 0 a 5 |
| `moderado` | 3.509 | 6 a 19 |
| `elevado` | 991 | 20 a 702 |

O nível é relativo (quantil), não absoluto: indica onde há mais registros, não prevê crime.

## LGPD por coluna

`LOGRADOURO` e `NUMERO_LOGRADOURO` não existem em nenhuma tabela. `latitude`/`longitude` existem só em `raw.*` (texto) e `bronze.*`; da silver em diante só `h3_r9`. `bairro` é rótulo de região. Os relatos são fictícios, sem dado pessoal.
