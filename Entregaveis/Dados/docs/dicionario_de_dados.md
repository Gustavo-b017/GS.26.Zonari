# Dicionário de dados: Zonari, pipeline de dados

Gerado por `relatorio/dicionario.py` a partir do DuckDB real (`DESCRIBE`, contagens e exemplos); nada vem do plano. Um arquivo DuckDB, um schema por camada. Execução de referência: SSP-SP, todos os anos do índice (capital) + 150 relatos FICTÍCIOS.

Detalhe por camada: [raw](dicionario_raw.md), [bronze](dicionario_bronze.md), [silver](dicionario_silver.md), [gold](dicionario_gold.md).

## Contagens reais (`qualidade.json`)

| tabela | linhas |
|---|---|
| `bronze.relatos` | 150 |
| `bronze.ssp_bo` | 1.833.922 |
| `gold.atencao_hexagono` | 10.100 |
| `gold.atencao_trimestral_hexagono` | 191.900 |
| `gold.serie_mensal_hexagono` | 575.700 |
| `raw.ingest_log` | 10 |
| `raw.relatos` | 150 |
| `raw.ssp_bo` | 1.833.941 |
| `silver.relatos` | 150 |
| `silver.ssp_bo` | 1.833.297 |

`raw.ingest_log`: 2022/JAN-JUN 583.999 lidas / 236.177 da capital / 52.122 sem localização; 2022/JUL-DEZ 613.974 lidas / 250.687 da capital / 48.729 sem localização; 2023/JAN-JUN 618.397 lidas / 249.354 da capital / 49.079 sem localização; 2023/JUL-DEZ 623.514 lidas / 252.145 da capital / 49.528 sem localização; 2024/JAN-JUN 592.391 lidas / 237.639 da capital / 47.170 sem localização; 2024/JUL-DEZ 599.423 lidas / 239.274 da capital / 47.447 sem localização; 2025/JAN-JUN 585.427 lidas / 234.461 da capital / 47.262 sem localização; 2025/JUL-DEZ 575.705 lidas / 233.443 da capital / 44.927 sem localização; 2026/JAN-JUN 555.404 lidas / 223.712 da capital / 33.633 sem localização; 2026/JUL-DEZ 259.496 lidas / 106.978 da capital / 10.032 sem localização. Removidos: dedup técnica na bronze = 19 linhas; dedup de negócio na silver = 3; descartados na silver por flag bloqueante de data = 622. Sem localização (descartados na raw, só contados): 429.929 de 2.263.870 da capital. `bo_id` (delegacia, `num_bo` e `ano_bo` unidos por barra vertical) distintos na bronze: 1.826.798 BOs em 1.833.922 linhas; a linha é BO x natureza, então 6.977 BOs aparecem em mais de uma linha (máximo 4).

## Cobertura temporal e deduplicação

`silver.ssp_bo.data_ocorrencia`: de 2000-01-27 a 2026-09-30 (data do fato, não do registro; BO registrado depois traz fato antigo). Linhas na silver por ano do fato: 2000 = 28, 2001 = 20, 2002 = 144, 2003 = 62, 2004 = 47, 2005 = 27, 2006 = 28, 2007 = 25, 2008 = 16, 2009 = 25, 2010 = 25, 2011 = 105, 2012 = 156, 2013 = 148, 2014 = 264, 2015 = 261, 2016 = 130, 2017 = 68, 2018 = 119, 2019 = 219, 2020 = 1.088, 2021 = 5.629, 2022 = 385.390, 2023 = 402.328, 2024 = 381.605, 2025 = 374.377, 2026 = 280.963. A série mensal da gold começa em jan do ano do arquivo mais antigo; fato anterior a isso fica fora da linha do tempo (mas conta em `atencao_hexagono`).

Layouts entre anos (harmonizados em `raw.py`, mapa `ALIAS`): 2022 usa `CIDADE` e `DESCR_PERIODO`; 2023 em diante usa `NOME_MUNICIPIO` e `DESC_PERIODO`; 2022 vem com texto preenchido com espaços à direita (removidos). Aba sem coluna essencial é ignorada e registrada em `raw.ingest_log` (`status`, `motivo`).

Dedup técnica (bronze): linha idêntica (delegacia, `num_bo`, `ano_bo`, rubrica, natureza, data, hora, lat, lon, comparadas como texto) fica uma, a do arquivo mais recente. Dedup de negócio (silver, BO x natureza): o mesmo (delegacia, `num_bo`, `ano_bo`, rubrica, natureza) em mais de um arquivo fica só no arquivo mais recente (versão atualizada do BO); repetições dentro de um mesmo arquivo continuam.

## Flags de qualidade (`bronze.ssp_bo`, % das linhas)

BO sem localização utilizável (lat/lon nulos, zero, não numéricos ou fora da caixa de SP) nem entra: é descartado na raw e contado em `raw.ingest_log.linhas_sem_localizacao`. Bloqueantes (a linha não passa para a silver): `flag_data_ausente`, `flag_data_fora_intervalo` (antes de 2000 ou depois do fim do ano do arquivo; não depende do dia da execução). `flag_hora_ausente` não bloqueia (período `indefinido`). Relatos: `flag_data_ausente`, `flag_coord_ausente`, `flag_categoria_invalida`, `flag_texto_curto`, todas 0% (relatos gerados limpos).

| flag | % |
|---|---|
| `flag_data_ausente` | 0.02% |
| `flag_data_fora_intervalo` | 0.01% |
| `flag_hora_ausente` | 31.48% |

## Categorias (`silver.ssp_bo.categoria`)

Regra em `zonari_dados/silver.py`, sobre `natureza_apurada` e `rubrica` sem acento e em minúsculas, na ordem:

| categoria | regra | linhas na silver |
|---|---|---|
| `furto` | natureza ou rubrica começa com `furto` | 1.098.375 |
| `roubo` | começa com `roubo`, ou natureza começa com `latroc` | 545.906 |
| `contra_pessoa` | natureza em: lesao corporal dolosa, homicidio doloso, tentativa de homicidio, estupro, estupro de vulneravel, extorsao mediante sequestro, lesao corporal seguida de morte | 93.015 |
| `outros` | todo o resto | 96.001 |

Export para a IA Generativa: só `furto`, `roubo` e `outro` (`contra_pessoa` e `outros` viram `outro`).

Períodos (`silver.ssp_bo.periodo`): indefinido 577.049, madrugada 199.944, manha 289.287, noite 425.819, tarde 341.198.

## Domínio dos campos categóricos (valores reais e linhas)

| tabela.coluna | valores (linhas) | significado |
|---|---|---|
| `raw.ssp_bo.desc_periodo` | `NULL` (971.254), `(nulo)` (310.226), `A tarde` (134.802), `A noite` (131.526), `Pela manhã` (114.602), `De madrugada` (85.931), `A NOITE` (18.601), `A TARDE` (18.092), `PELA MANHÃ` (17.150), `DE MADRUGADA` (13.058), `Em hora incerta` (9.811), `EM HORA INCERTA` (8.888) | período como a SSP informa (opcional) |
| `silver.ssp_bo.categoria` | `furto` (1.098.375), `roubo` (545.906), `outros` (96.001), `contra_pessoa` (93.015) | categoria do Zonari |
| `silver.ssp_bo.periodo` | `indefinido` (577.049), `noite` (425.819), `tarde` (341.198), `manha` (289.287), `madrugada` (199.944) | período derivado da hora |
| `silver.relatos.categoria` | `iluminação` (42), `furto` (40), `roubo` (26), `perturbação` (18), `outro` (17), `golpe digital` (7) | categoria do relato (vocabulário próprio) |
| `gold.atencao_hexagono.nivel_atencao` | `baixo` (5.600), `moderado` (3.509), `elevado` (991) | estado atual: ver faixas abaixo |
| `gold.atencao_trimestral_hexagono.nivel_atencao` | `baixo` (102.877), `moderado` (70.609), `elevado` (18.414) | por trimestre, mesma regra |

## Regra do `nivel_atencao` (`gold.atencao_hexagono`)

`indice_atencao = bos_90d + relatos_90d`, janelas relativas à maior `data_ocorrencia` da silver (não a hoje). Nível:

- `baixo` se `indice_atencao = 0`, ou se `percent_rank` do índice < 0,5;
- `moderado` se `percent_rank` >= 0,5 e < 0,9;
- `elevado` se `percent_rank` >= 0,9 (top 10%).

| nível | hexágonos | faixa do índice |
|---|---|---|
| `baixo` | 5.600 | 0 a 5 |
| `moderado` | 3.509 | 6 a 19 |
| `elevado` | 991 | 20 a 708 |

O nível é relativo (quantil), não absoluto: indica onde há mais registros, não prevê crime.

## Semente do MVP (`exportar_app`)

`score` = `percent_rank` de `indice_atencao_12m` (BOs + relatos em 365 dias) sobre todos os hexágonos, 4 casas; `nivel_atencao` pelos mesmos cortes (0,9 e 0,5) sobre o `score`; só hexágonos com `indice_atencao_12m` maior que 0. Colunas: `h3`, `score`, `nivel_atencao`, `bos_12m`, `bos_furto`, `bos_roubo`, `bos_contra_pessoa`, `bos_outros`, `total_relatos`, `bairro`.

## LGPD por coluna

`LOGRADOURO` e `NUMERO_LOGRADOURO` não existem em nenhuma tabela. `latitude`/`longitude` existem só em `raw.*` (texto) e `bronze.*`; da silver em diante só `h3_r9`. `bairro` é rótulo de região. Os relatos são fictícios, sem dado pessoal.
