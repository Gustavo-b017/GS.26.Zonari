## 1. Problema e ODS 11

O Zonari (MVP do CitizenTech) quer mostrar ao morador onde há mais registros de ocorrência na cidade, em uma unidade espacial pequena e sem expor ninguém. A fonte pública mais completa é a base de boletins de ocorrência da SSP-SP: um xlsx de cerca de 190 MB por ano (2022 a 2026, 5 arquivos, 5.607.730 linhas no estado inteiro), com layouts diferentes entre anos, coordenadas sujas e campo de endereço. O MVP precisa de histórico para mostrar a evolução de cada região numa linha do tempo. Como está, o dado não serve ao mapa nem à IA Generativa do projeto.

Este pipeline transforma esse bruto em tabelas confiáveis por hexágono H3 (resolução 9), com qualidade medida e privacidade garantida por construção. Ele apoia o ODS 11 (cidades e comunidades sustentáveis, em particular espaços públicos seguros e informação aberta para o cidadão): transparência de dados públicos sem identificar pessoas ou endereços.

O dado de BO é registro de ocorrência, não medida de risco: o índice mostra onde há mais registros, não prevê crime. O vocabulário do produto é "atenção", nunca "perigo".

## 2. Arquitetura

![Arquitetura do pipeline: fontes, Airflow (Docker), camadas DuckDB e saídas](../docs/arquitetura.png)

Fluxo: o portal da SSP-SP (índice JSON e um xlsx por ano, todos descobertos pelo índice) e o CSV de relatos fictícios entram no Airflow (Docker, `airflow standalone`). A DAG `zonari_bo_h3` tem 8 tasks lineares (extrair, raw_ssp, raw_relatos, bronze, silver, gold, qualidade, exportar) que gravam em um único arquivo DuckDB, um schema por camada. Saem o relatório de qualidade (`qualidade.json`) e o export JSON dos hexágonos de maior atenção, no formato de entrada da IA Generativa (`aviso --arquivo`), que também serve ao MVP.

Pontos de LGPD no diagrama: `LOGRADOURO` e `NUMERO_LOGRADOURO` nunca entram; latitude e longitude existem só até a bronze; da silver em diante só H3 res 9 (hexágono menor que um bairro).

## 3. Decisões

- **ELT em camadas (medalhão).** Raw guarda o dado como veio (tudo VARCHAR + linhagem), bronze tipa e sinaliza, silver filtra e anonimiza, gold agrega. Cada camada é reconstruível da anterior e auditável por contagem.
- **DuckDB.** Um arquivo, SQL analítico, lê e agrega centenas de milhares de linhas em segundos (2.1 s a gold) sem servidor. Em contrapartida admite um escritor por vez, por isso as tasks são lineares.
- **Airflow standalone em Docker.** Sobe com um comando, mostra DAG, logs e histórico. É ambiente de desenvolvimento: usa SQLite e SequentialExecutor (a própria UI avisa). Em produção: Postgres como metadata DB, LocalExecutor ou Celery, warehouse com múltiplos escritores no lugar do DuckDB, `schedule` mensal e segredos em secret backend. Isto não foi implementado.
- **Idempotência.** Toda camada usa `CREATE OR REPLACE`; rodar duas vezes dá as mesmas contagens (teste automatizado). O download da SSP usa cache por tamanho e Last-Modified.
- **Flags de qualidade que sinalizam, não corrigem.** A bronze marca data ausente ou fora de 2000..hoje, hora ausente, coordenada ausente, zero ou fora da caixa de São Paulo. A silver descarta só as flags bloqueantes; hora ausente não bloqueia (período `indefinido`). O relatório de qualidade mede cada flag e o que foi removido por etapa.
- **LGPD por desenho.** `LOGRADOURO` e `NUMERO_LOGRADOURO` nem são lidos; a amostra versionada também não os tem. A coordenada só vive até a bronze, para calcular o H3. Testes automatizados cobrem as duas regras.
- **Filtro da capital por igualdade exata** (`S.PAULO`, depois de tirar espaços das pontas: 2022 traz texto preenchido), porque existe o município `PAULO DE FARIA`.
- **Histórico multi-ano.** A DAG ingere por padrão todos os anos do índice (`anos=todos`). A raw lê aba por aba e anexa, então o pico de memória não cresce com o nº de anos. Os layouts diferem (2022 usa `CIDADE` e `DESCR_PERIODO`; 2022 a 2024 não têm `DESCR_TIPOLOCAL`): um mapa pequeno de nomes (`ALIAS`) harmoniza; coluna essencial ausente ignora a aba com motivo em `raw.ingest_log`, nunca em silêncio. Dedup entre anos na bronze: fica a linha do arquivo mais recente; repetição legítima de BO x natureza dentro de um arquivo permanece.
- **Linha do tempo na gold.** `serie_mensal_hexagono` é uma grade densa (hexágono x mês, zeros incluídos) com categoria, média móvel de 3 meses e variação sobre o mesmo mês do ano anterior; `atencao_trimestral_hexagono` guarda o nível de atenção por trimestre; `atencao_hexagono` segue sendo o estado atual.
- **Relatos de moradores são fictícios.** O MVP ainda não existe; 150 relatos gerados com seed fixa passam pelas mesmas camadas e são cruzados na gold. Quando o MVP existir, a fonte é trocada.

## 4. Dicionário de dados

Tipos, contagens e exemplos vêm do DuckDB real (`DESCRIBE`), gerados por `relatorio/dicionario.py`. Os arquivos completos estão em `docs/dicionario_de_dados.md` e `docs/dicionario_<camada>.md`. Resumo das tabelas:

| tabela | grão | linhas |
|---|---|---|
| `raw.ssp_bo` | linha da planilha SSP (capital) | 2.263.870 |
| `raw.relatos` | relato do CSV | 150 |
| `raw.ingest_log` | arquivo x aba lida | 10 |
| `bronze.ssp_bo` | linha única tipada, com flags | 2.263.840 |
| `bronze.relatos` | relato único tipado | 150 |
| `silver.ssp_bo` | linha válida, sem coordenada, com H3 | 1.833.301 |
| `silver.relatos` | relato válido, com H3 | 150 |
| `gold.atencao_hexagono` | hexágono H3 res 9 (estado atual) | 10.100 |
| `gold.serie_mensal_hexagono` | hexágono x mês (linha do tempo) | 575.700 |
| `gold.atencao_trimestral_hexagono` | hexágono x trimestre (nível de atenção) | 191.900 |

**Camada raw.** Dado como veio da fonte: tudo VARCHAR mais linhagem. Só a capital (`NOME_MUNICIPIO = 'S.PAULO'`). `LOGRADOURO` e `NUMERO_LOGRADOURO` nunca são lidos.

### `raw.ingest_log`

Linhas na execução real: **10**. Grão e chave: 1 linha por (arquivo, aba) lida. Chave: (`arquivo`, `aba`).

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `arquivo` | VARCHAR | Arquivo xlsx lido | Nome do arquivo. | SPDadosCriminais_2025.xlsx |
| `aba` | VARCHAR | Aba da planilha | Uma por semestre; abas `CAMPOS*` (dicionário de campos) não são lidas. | JUL-DEZ_2024 |
| `linhas_lidas` | BIGINT | Linhas da aba (estado todo) | Contador do laço de leitura. | 613974 |
| `linhas_capital` | BIGINT | Linhas com `S.PAULO` | Contador do filtro (valor sem espaços nas pontas); a soma é `count(raw.ssp_bo)`. | 249354 |
| `status` | VARCHAR | `ok` ou `ignorada` | `ignorada` = aba sem alguma coluna essencial, não harmonizável. | ok |
| `motivo` | VARCHAR | Por que a aba foi ignorada | Colunas essenciais ausentes; nulo quando `ok`. | - |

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
| `_ingested_at` | TIMESTAMP | Momento da ingestão na raw | `datetime.now()` do lote. | 2026-11-10 11:41:43.204274 |
| `_row_id` | BIGINT | Identificador sequencial da linha na raw | Chave técnica; liga bronze e raw e o H3 na silver. | 7 |

### `raw.ssp_bo`

Linhas na execução real: **2.263.870**. Grão e chave: 1 linha da planilha SSP da capital (sem unicidade garantida). Chave técnica: `_row_id`.

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `nome_delegacia` | VARCHAR | Delegacia de registro | `NOME_DELEGACIA`; entra no `bo_id`. Não é dado pessoal. | DEL.POL.S.CAETANO DO SUL |
| `nome_municipio` | VARCHAR | Município do BO | `NOME_MUNICIPIO` (`CIDADE` em 2022); só `S.PAULO` (igualdade exata, sem espaços nas pontas) é gravado. | S.PAULO |
| `num_bo` | VARCHAR | Número do boletim | `NUM_BO`, texto. | 12.0 |
| `ano_bo` | VARCHAR | Ano do boletim | `ANO_BO`, texto; o Excel entrega número (ex.: `2025.0`), a bronze converte para inteiro. | 2022.0 |
| `data_ocorrencia_bo` | VARCHAR | Data da ocorrência como veio | `DATA_OCORRENCIA_BO`: ISO ou serial do Excel. | 2022-01-02 |
| `hora_ocorrencia_bo` | VARCHAR | Hora da ocorrência como veio | `HORA_OCORRENCIA_BO`: ISO ou fração do dia. | 01:10:00 |
| `desc_periodo` | VARCHAR | Período informado pela SSP | `DESC_PERIODO` (`DESCR_PERIODO` em 2022). Opcional. | A NOITE |
| `descr_tipolocal` | VARCHAR | Tipo de local | `DESCR_TIPOLOCAL`; 2022 a 2024 não têm, usa `DESCR_SUBTIPOLOCAL`. Opcional. | Hospedagem |
| `bairro` | VARCHAR | Bairro | `BAIRRO`. | SE |
| `latitude` | VARCHAR | Latitude como texto | `LATITUDE`. Só existe até a bronze. | -23.549289561 |
| `longitude` | VARCHAR | Longitude como texto | `LONGITUDE`. Só existe até a bronze. | -46.625614915 |
| `rubrica` | VARCHAR | Rubrica (tipo legal) | `RUBRICA`. | Furto (art. 155) |
| `descr_conduta` | VARCHAR | Conduta | `DESCR_CONDUTA`. | OUTROS |
| `natureza_apurada` | VARCHAR | Natureza apurada | `NATUREZA_APURADA`. | FURTO - OUTROS |
| `_source_file` | VARCHAR | Arquivo de origem da linha | Nome do xlsx (SSP) ou csv (relatos). | SPDadosCriminais_2022.xlsx |
| `_ingested_at` | TIMESTAMP | Momento da ingestão na raw | `datetime.now()` do lote. | 2026-11-10 11:38:24.586730 |
| `_row_id` | BIGINT | Identificador sequencial da linha na raw | Chave técnica; liga bronze e raw e o H3 na silver. | 7 |

**Camada bronze.** Tipagem, flags de qualidade (sinalizam, não resolvem) e dedup técnica. Única camada com latitude e longitude.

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

**Camada silver.** Dado confiável: sem linhas com flag bloqueante, sem coordenada, com categoria, período e célula H3 res 9.

### `silver.relatos`

Linhas na execução real: **150**. Grão e chave: 1 relato válido. Chave: `relato_id`.

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `relato_id` | VARCHAR | Id do relato | Da bronze. | rel-0008 |
| `data_relato` | DATE | Data | Da bronze. | 2025-08-09 |
| `ano_mes` | VARCHAR | Mês | `%Y-%m`. | 2025-08 |
| `categoria` | VARCHAR | Categoria do relato (vocabulário próprio) | Da bronze. | furto |
| `bairro` | VARCHAR | Bairro em maiúsculas | `upper`. | BOM RETIRO |
| `texto` | VARCHAR | Texto fictício | Da bronze. | Pessoas relatam furto de objetos e |
| `confirmacoes` | INTEGER | Confirmações | Da bronze. | 1 |
| `h3_r9` | VARCHAR | Célula H3 res 9 | Calculada da coordenada, que é descartada. | 89a8100726bffff |

### `silver.ssp_bo`

Linhas na execução real: **1.833.301**. Grão e chave: Mesmo grão da bronze, só linhas sem flag bloqueante. Sem coordenada e sem `_row_id`.

| coluna | tipo | descrição | origem / regra | exemplo |
|---|---|---|---|---|
| `bo_id` | VARCHAR | `nome_delegacia`, `num_bo` e `ano_bo` unidos por barra vertical | Da bronze; repete quando o BO tem mais de uma natureza (linha = BO x natureza). | ASS POL CIVIL MIN PUB SP¦DW1478¦2025 |
| `data_ocorrencia` | DATE | Data da ocorrência | Da bronze (flags bloqueantes = falso). | 2000-03-17 |
| `ano_mes` | VARCHAR | Mês de referência | `strftime(data_ocorrencia, '%Y-%m')`. | 2000-03 |
| `periodo` | VARCHAR | Período do dia | hora < 6 madrugada; < 12 manha; < 18 tarde; senão noite; hora nula = indefinido. | indefinido |
| `categoria` | VARCHAR | Categoria do Zonari | Mapeamento por natureza/rubrica (seção Categorias). | contra_pessoa |
| `bairro` | VARCHAR | Bairro em maiúsculas | `upper(bairro)`; só rótulo de região. | - |
| `h3_r9` | VARCHAR | Célula H3 resolução 9 | `h3.latlng_to_cell(lat, lon, 9)` na silver; coordenada descartada. | 89a81000003ffff |

**Camada gold.** Pronta para uso do MVP e da IA: atenção por hexágono e série mensal. Vocabulário de atenção, nunca de perigo.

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
| `total_relatos` | BIGINT | Relatos fictícios no hexágono | `count(*)` de `silver.relatos`. | 0 |
| `relatos_90d` | BIGINT | Relatos dos últimos 90 dias | Mesma referência. | 0 |
| `bairro_principal` | VARCHAR | Rótulo da região | `mode(bairro)` dos BOs (ou dos relatos se não houver BO). | AGUA RASA |
| `indice_atencao` | BIGINT | Índice de atenção | `bos_90d + relatos_90d`. | 0 |
| `nivel_atencao` | VARCHAR | Nível de atenção | Ver regra do `nivel_atencao`. | baixo |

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

### Flags de qualidade (`bronze.ssp_bo`, % das linhas)

Bloqueantes (a linha não passa para a silver): `flag_data_ausente`, `flag_data_fora_intervalo`, `flag_coord_ausente`, `flag_coord_zero`, `flag_coord_fora_sp`. `flag_hora_ausente` não bloqueia (período `indefinido`). Relatos: `flag_data_ausente`, `flag_coord_ausente`, `flag_categoria_invalida`, `flag_texto_curto`, todas 0% (relatos gerados limpos).

| flag | % |
|---|---|
| `flag_data_ausente` | 0.15% |
| `flag_data_fora_intervalo` | 0.01% |
| `flag_hora_ausente` | 34.14% |
| `flag_coord_ausente` | 9.94% |
| `flag_coord_zero` | 8.89% |
| `flag_coord_fora_sp` | 0.16% |

### Categorias (`silver.ssp_bo.categoria`)

Regra em `zonari_dados/silver.py`, sobre `natureza_apurada` e `rubrica` sem acento e em minúsculas, na ordem:

| categoria | regra | linhas na silver |
|---|---|---|
| `furto` | natureza ou rubrica começa com `furto` | 1.098.378 |
| `roubo` | começa com `roubo`, ou natureza começa com `latroc` | 545.906 |
| `contra_pessoa` | natureza em: lesao corporal dolosa, homicidio doloso, tentativa de homicidio, estupro, estupro de vulneravel, extorsao mediante sequestro, lesao corporal seguida de morte | 93.015 |
| `outros` | todo o resto | 96.002 |

Export para a IA Generativa: só `furto`, `roubo` e `outro` (`contra_pessoa` e `outros` viram `outro`).

Períodos (`silver.ssp_bo.periodo`): indefinido 577.049, madrugada 199.944, manha 289.288, noite 425.819, tarde 341.201.

### Regra do `nivel_atencao` (`gold.atencao_hexagono`)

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

### LGPD por coluna

`LOGRADOURO` e `NUMERO_LOGRADOURO` não existem em nenhuma tabela. `latitude`/`longitude` existem só em `raw.*` (texto) e `bronze.*`; da silver em diante só `h3_r9`. `bairro` é rótulo de região. Os relatos são fictícios, sem dado pessoal.


## 5. Evidências da execução

Execução real em 2026-11-10, DAG `zonari_bo_h3`, run `ssp_todos_2` (dado real SSP-SP, todos os anos do índice: 2022 a 2026), todas as tasks em `success`. Airflow 2.10.5, duckdb 1.1.3 e pandas 2.1.4 no container.

![Lista de DAGs no Airflow](../evidencias/prints/01_lista_dags.png)

![Grid da DAG: run ssp_todos_2 verde (4 min 49 s); a coluna vermelha é o ssp_todos_1, que falhou por queda de conexão com a SSP e foi corrigido](../evidencias/prints/02_grid_run_ssp_todos_2.png)

![Graph view da DAG: oito tasks em sequência, todas success](../evidencias/prints/03_graph_dag.png)

![Log da task raw_ssp: dez abas (2022 a 2026), linhas lidas e da capital por aba](../evidencias/prints/04_log_raw_ssp.png)

Duração por task do run `ssp_todos_2` (`airflow tasks states-for-dag-run`, `evidencias/execucao_2026-11-10.md`):

| task | estado | duração (s) |
|---|---|---|
| extrair | success | 0.7 |
| raw_ssp | success | 237.8 |
| raw_relatos | success | 0.6 |
| bronze | success | 8.5 |
| silver | success | 5.3 |
| gold | success | 2.1 |
| qualidade | success | 0.3 |
| exportar | success | 0.8 |

Run completo de 289 s (inclui a latência de agendamento entre tasks). `extrair` levou menos de 1 s porque os cinco xlsx já estavam no cache; `raw_ssp` domina porque lê dez abas de cerca de 600 mil linhas cada.

Dados carregados: consulta DuckDB feita depois da execução (`scripts/consulta_camadas.py`, saída em `evidencias/consulta_camadas.txt`).

![Consulta DuckDB: linhas por tabela, níveis de atenção e top 10 hexágonos](../evidencias/prints/05_consulta_camadas.png)

### Cobertura temporal e linhas por ano

Cobertura da silver (`data_ocorrencia`): 2000-01-27 a 2026-09-30. A linha do tempo da gold vai de 2022-01 até o último mês completo da fonte. Pico de memória do container: 4,4 GiB (oscila por aba, não cresce com os anos).

| arquivo (ano) | raw | bronze |
|---|---|---|
| 2022 | 486.864 | 486.858 |
| 2023 | 501.499 | 501.488 |
| 2024 | 476.913 | 476.904 |
| 2025 | 467.904 | 467.900 |
| 2026 | 330.690 | 330.690 |
| total | 2.263.870 | 2.263.840 |

| ano do fato | bronze | silver |
|---|---|---|
| 2022 | 482.620 | 385.390 |
| 2023 | 500.412 | 402.329 |
| 2024 | 475.832 | 381.607 |
| 2025 | 465.930 | 374.377 |
| 2026 | 322.967 | 280.964 |

Fato anterior a 2022 (BO registrado depois) fica na silver, fora da série mensal.

### Qualidade (`qualidade.json`, todos os anos)

Dedup técnica na bronze: 30 linhas removidas. Descartadas na silver por flag bloqueante: 430.539 (19,0% da bronze); a silver mantém 1.833.301 BOs. Flags na bronze.ssp_bo:

| flag | % das linhas |
|---|---|
| `flag_data_ausente` | 0.15% |
| `flag_data_fora_intervalo` | 0.01% |
| `flag_hora_ausente` | 34.14% |
| `flag_coord_ausente` | 9.94% |
| `flag_coord_zero` | 8.89% |
| `flag_coord_fora_sp` | 0.16% |

Hexágonos por nível de atenção: {baixo: 5600, elevado: 991, moderado: 3509}.

### Top 10 hexágonos (H3 res 9, sem endereço)

O bairro é só rótulo de região (moda do `BAIRRO` dos BOs do hexágono).

| h3_r9 | região | BOs total | BOs 90d | BOs 30d | relatos | relatos 90d | índice | nível |
|---|---|---|---|---|---|---|---|---|
| `89a8100c333ffff` | BOM RETIRO | 4.949 | 702 | 266 | 0 | 0 | 702 | elevado |
| `89a8100cc6bffff` | BARRA FUNDA | 2.486 | 543 | 179 | 0 | 0 | 543 | elevado |
| `89a8100e80fffff` | PINHEIROS | 3.252 | 335 | 65 | 2 | 0 | 335 | elevado |
| `89a8100c173ffff` | REPUBLICA | 4.077 | 290 | 99 | 0 | 0 | 290 | elevado |
| `89a8100cc6fffff` | BARRA FUNDA | 2.316 | 269 | 80 | 0 | 0 | 269 | elevado |
| `89a8100dd0bffff` | SANTANA | 3.665 | 232 | 75 | 0 | 0 | 232 | elevado |
| `89a8100c197ffff` | CONSOLACAO | 4.462 | 230 | 83 | 0 | 0 | 230 | elevado |
| `89a8100c147ffff` | REPUBLICA | 5.466 | 221 | 66 | 0 | 0 | 221 | elevado |
| `89a8100c187ffff` | CONSOLACAO | 3.540 | 215 | 47 | 0 | 0 | 215 | elevado |
| `89a8100c17bffff` | REPUBLICA | 5.806 | 214 | 74 | 0 | 0 | 214 | elevado |

Grão da bronze: linha = BO x natureza. O `bo_id` (`nome_delegacia`, `num_bo` e `ano_bo` inteiro, unidos por barra vertical) identifica o BO e repete entre as naturezas dele: 2.253.266 BOs em 2.263.840 linhas.

Reexecução (`ssp_todos_3`, mesmo dado, com cache): o download foi pulado e as contagens das dez tabelas ficaram idênticas às do `ssp_todos_2` (`evidencias/execucao_2026-11-10.md`, seção "Histórico multi-ano").

Testes automatizados (`evidencias/testes.txt`): 15 passed in 3.35s.

## 6. Como rodar

```
cd Entregaveis/Dados
docker compose up -d --build                 # UI em http://localhost:8080
docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt
docker compose exec airflow airflow dags unpause zonari_bo_h3
docker compose exec airflow airflow dags trigger zonari_bo_h3 -c '{"fonte":"ssp","anos":"todos"}'
docker compose exec airflow airflow dags trigger zonari_bo_h3 -c '{"fonte":"amostra"}'
```

Sem Airflow: `python -m venv .venv`, instalar `requirements.txt` e rodar `ZONARI_FONTE=amostra python -m zonari_dados` (todas as etapas) e `python -m pytest`. Resultado do dado real em `data/`, da amostra em `data/amostra/`. No Windows o Airflow não roda nativo: use Docker.

## 7. Limitações reais

- Os relatos de moradores são fictícios (150 linhas geradas); o produto final usará a fonte real do MVP.
- Cerca de 19,0% dos BOs da capital não têm coordenada utilizável (ausente, zero ou fora de São Paulo) e ficam fora da silver e da gold; a cobertura por hexágono é subestimada e enviesada para onde o registro traz coordenada.
- Hora ausente em 34,14% dos BOs: viram período `indefinido`.
- Pico de memória de 4,4 GiB no container durante `raw_ssp` (o calamine carrega a aba inteira; a leitura é aba por aba, então não cresce com os anos); o Docker Desktop precisa de pelo menos 6 GiB.
- O último mês e o último trimestre da fonte podem estar subestimados (BOs registrados depois); fatos anteriores a 2022 ficam fora da linha do tempo.
- Cada ano é um arquivo de cerca de 200 MB; o histórico completo tem cerca de 1 GB em cache e 5 downloads na 1ª execução.
- `airflow.db` e logs ficam no filesystem do container: `docker compose down` zera o histórico de execuções (os dados em `data/` persistem). Por isso as evidências foram capturadas logo após a execução.
- Versões diferentes: o container usa duckdb 1.1.3 e pandas 2.1.4 (constraint oficial do Airflow 2.10.5); localmente `requirements.txt` fixa duckdb 2.0.0. O SQL usado é comum às duas.
- O Airflow standalone é de desenvolvimento (SQLite, SequentialExecutor); ver nota de produção na seção 3.
- Índice e nível de atenção são relativos (quantis) e medem registros, não risco.
