# Dicionário de dados: camada gold

Voltar: [índice](dicionario_de_dados.md).


Pronta para uso do MVP e da IA: atenção por hexágono (estado atual), série mensal e nível por trimestre. Vocabulário de atenção, nunca de perigo.

### `gold.atencao_hexagono`

Linhas na execução real: **10.100**. Grão e chave: 1 linha por hexágono H3 res 9. Chave: `h3_r9`.

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `h3_r9` | VARCHAR | Célula H3 res 9 (chave) | Full join de BOs da silver com relatos. | 89a81000027ffff |
| `total_bos` | BIGINT | BOs no período todo da silver | `count(*)` por hexágono. | 1 |
| `bos_furto` | BIGINT | BOs de furto | `categoria = 'furto'`. | 0 |
| `bos_roubo` | BIGINT | BOs de roubo | `categoria = 'roubo'`. | 0 |
| `bos_contra_pessoa` | BIGINT | BOs contra a pessoa | `categoria = 'contra_pessoa'`. | 0 |
| `bos_outros` | BIGINT | Demais BOs | `categoria = 'outros'`. | 0 |
| `bos_madrugada` | BIGINT | BOs na madrugada | `periodo`. | 0 |
| `bos_manha` | BIGINT | BOs de manhã | `periodo`. | 0 |
| `bos_tarde` | BIGINT | BOs à tarde | `periodo`. | 0 |
| `bos_noite` | BIGINT | BOs à noite | `periodo`. | 0 |
| `bos_periodo_indefinido` | BIGINT | BOs sem hora | `periodo = 'indefinido'`. | 0 |
| `bos_90d` | BIGINT | BOs nos 90 dias até a referência | `data > ref - 90`; ref = maior `data_ocorrencia` da silver. | 0 |
| `bos_30d` | BIGINT | BOs nos 30 dias até a referência | `data > ref - 30`. | 0 |
| `bos_12m` | BIGINT | BOs nos 12 meses até a referência | `data > ref - 365`; mesma referência. | 0 |
| `total_relatos` | BIGINT | Relatos fictícios no hexágono | `count(*)` de `silver.relatos`. | 0 |
| `relatos_90d` | BIGINT | Relatos dos últimos 90 dias | Mesma referência. | 0 |
| `relatos_12m` | BIGINT | Relatos dos últimos 12 meses | `(ref - 365, ref]`; mesma referência. | 0 |
| `bairro_principal` | VARCHAR | Rótulo da região | `mode(bairro)` dos BOs (ou dos relatos se não houver BO). | AGUA RASA |
| `indice_atencao` | BIGINT | Índice de atenção | `bos_90d + relatos_90d`. | 0 |
| `indice_atencao_12m` | BIGINT | Índice de atenção (12 meses) | `bos_12m + relatos_12m`; base do `score` da semente do app. | 0 |
| `nivel_atencao` | VARCHAR | Nível de atenção | Ver regra do `nivel_atencao` (índice de 90 dias). | baixo |

### `gold.atencao_trimestral_hexagono`

Linhas na execução real: **191.900**. Grão e chave: 1 linha por hexágono e trimestre (evolução do nível de atenção). Chave: (`h3_r9`, `trimestre`).

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `h3_r9` | VARCHAR | Célula H3 res 9 | Chave composta com `trimestre`. Grade densa, como a série mensal. | 89a81000003ffff |
| `trimestre` | VARCHAR | Trimestre `AAAA-Tn` | Agrupa `serie_mensal_hexagono` por trimestre civil. | 2022-T1 |
| `indice_atencao` | INTEGER | BOs no trimestre | Soma de `total_bos` do trimestre (mesma ideia do índice atual, em janela civil). | 0 |
| `bos_furto` | INTEGER | BOs de furto no trimestre | Soma da série mensal. | 0 |
| `bos_roubo` | INTEGER | BOs de roubo no trimestre | Soma da série mensal. | 0 |
| `nivel_atencao` | VARCHAR | Nível de atenção no trimestre | Mesma regra do estado atual (`percent_rank` >= 0,9 elevado, >= 0,5 moderado), calculada entre os hexágonos do próprio trimestre. | baixo |
| `trimestre_parcial` | BOOLEAN | Trimestre incompleto na fonte | Verdadeiro se o fim do trimestre passa da maior data da silver; o nível dele é subestimado. | False |

### `gold.serie_mensal_hexagono`

Linhas na execução real: **575.700**. Grão e chave: 1 linha por hexágono e mês (grade densa, linha do tempo). Chave: (`h3_r9`, `ano_mes`).

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `h3_r9` | VARCHAR | Célula H3 res 9 | Chave composta com `ano_mes`. Todo hexágono da silver aparece em todo mês (grade densa). | 89a81000003ffff |
| `ano_mes` | VARCHAR | Mês `AAAA-MM` | De jan do ano do arquivo mais antigo até o mês da maior data da silver, sem pular mês. | 2022-01 |
| `total_bos` | INTEGER | BOs no mês | `count(*)` da silver; 0 quando não houve BO. | 0 |
| `bos_furto` | INTEGER | BOs de furto no mês | `categoria = 'furto'`. | 0 |
| `bos_roubo` | INTEGER | BOs de roubo no mês | `categoria = 'roubo'`. | 0 |
| `bos_contra_pessoa` | INTEGER | BOs contra a pessoa no mês | `categoria = 'contra_pessoa'`. | 0 |
| `bos_outros` | INTEGER | Demais BOs no mês | `categoria = 'outros'`. | 0 |
| `total_relatos` | INTEGER | Relatos fictícios no mês | `count(*)` de `silver.relatos`. | 0 |
| `media_movel_3m` | DOUBLE | Média móvel de `total_bos` | Média do mês e dos 2 anteriores (nos 2 primeiros, só os existentes); arredondada a 2 casas. | 0.0 |
| `bos_ano_anterior` | INTEGER | `total_bos` do mesmo mês um ano antes | `lag(total_bos, 12)`; nulo nos 12 primeiros meses. | 0 |
| `var_ano_anterior_pct` | DOUBLE | Variação % sobre o mesmo mês do ano anterior | `100 x (total_bos - anterior) / anterior`; nulo se não há ano anterior ou ele foi 0. | -100.0 |
| `mes_parcial` | BOOLEAN | Mês incompleto na fonte | Verdadeiro só no último mês, quando a maior data da silver não é o último dia dele. | False |
