# Dicionário de dados: camada gold

Voltar: [índice](dicionario_de_dados.md).


Pronta para uso do MVP e da IA: atenção por hexágono e série mensal. Vocabulário de atenção, nunca de perigo.

### `gold.atencao_hexagono`

Linhas na execução real: **9.296**. Grão e chave: 1 linha por hexágono H3 res 9. Chave: `h3_r9`.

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
| `total_relatos` | BIGINT | Relatos fictícios no hexágono | `count(*)` de `silver.relatos`. | 0 |
| `relatos_90d` | BIGINT | Relatos dos últimos 90 dias | Mesma referência. | 0 |
| `bairro_principal` | VARCHAR | Rótulo da região | `mode(bairro)` dos BOs (ou dos relatos se não houver BO). |   |
| `indice_atencao` | BIGINT | Índice de atenção | `bos_90d + relatos_90d`. | 0 |
| `nivel_atencao` | VARCHAR | Nível de atenção | Ver regra do `nivel_atencao`. | baixo |

### `gold.serie_mensal_hexagono`

Linhas na execução real: **88.864**. Grão e chave: 1 linha por hexágono e mês. Chave: (`h3_r9`, `ano_mes`).

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `h3_r9` | VARCHAR | Célula H3 res 9 | Chave composta com `ano_mes`. | 89a8100000bffff |
| `ano_mes` | VARCHAR | Mês `AAAA-MM` | Da silver. | 2006-04 |
| `total_bos` | HUGEINT | BOs no mês | `sum` (HUGEINT por ser soma de inteiros). | 1 |
| `total_relatos` | HUGEINT | Relatos no mês | `sum`. | 0 |
