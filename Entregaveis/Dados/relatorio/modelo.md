## 1. Problema e ODS 11

O Zonari (MVP do CitizenTech) quer mostrar ao morador onde há mais registros de ocorrência na cidade, em uma unidade espacial pequena e sem expor ninguém. A fonte pública mais completa é a base de boletins de ocorrência da SSP-SP: um xlsx de cerca de {{xlsx_mb}} MB por ano ({{anos}}, {{n_anos}} arquivos, {{linhas_lidas}} linhas no estado inteiro), com layouts diferentes entre anos, coordenadas sujas e campo de endereço. O mapa do MVP precisa do estado atual por hexágono e o projeto precisa do histórico para acompanhar a evolução de cada região (linha do tempo da gold, base dos indicadores do pitch). Como está, o dado não serve ao mapa nem à IA Generativa do projeto.

Este pipeline transforma esse bruto em tabelas confiáveis por hexágono H3 (resolução 9), com qualidade medida e privacidade garantida por construção. Ele apoia o ODS 11 (cidades e comunidades sustentáveis, em particular espaços públicos seguros e informação aberta para o cidadão): transparência de dados públicos sem identificar pessoas ou endereços.

O dado de BO é registro de ocorrência, não medida de risco: o índice mostra onde há mais registros, não prevê crime. O vocabulário do produto é "atenção", nunca "perigo".

## 2. Arquitetura

![Arquitetura do pipeline: fontes, Airflow (Docker), camadas DuckDB e saídas](../docs/arquitetura.png)

Fluxo: o portal da SSP-SP (índice JSON e um xlsx por ano, todos descobertos pelo índice) e o CSV de relatos fictícios entram no Airflow (Docker, `airflow standalone`). A DAG `zonari_bo_h3` tem {{n_tasks}} tasks lineares (extrair, raw_ssp, raw_relatos, bronze, silver, gold, qualidade, exportar, exportar_app) que gravam em um único arquivo DuckDB, um schema por camada. Saem o relatório de qualidade (`qualidade.json`), o export JSON dos hexágonos de maior atenção, no formato de entrada da IA Generativa (`aviso --arquivo`), e o CSV `hexagonos.csv`, a semente do mapa do MVP (um hexágono por linha, só H3, contagens e rótulo de bairro; copiado para `app/backend/seed/`, de onde o MVP lê).

Pontos de LGPD no diagrama: `LOGRADOURO` e `NUMERO_LOGRADOURO` nunca entram; latitude e longitude existem só até a bronze; da silver em diante só H3 res 9 (hexágono menor que um bairro).

## 3. Decisões

- **ELT em camadas (medalhão).** Raw guarda o dado como veio (tudo VARCHAR + linhagem), bronze tipa e sinaliza, silver filtra e anonimiza, gold agrega. Cada camada é reconstruível da anterior e auditável por contagem.
- **DuckDB.** Um arquivo, SQL analítico, lê e agrega centenas de milhares de linhas em segundos ({{dur_gold}} s a gold) sem servidor. Em contrapartida admite um escritor por vez, por isso as tasks são lineares.
- **Airflow standalone em Docker.** Sobe com um comando, mostra DAG, logs e histórico. É ambiente de desenvolvimento: usa SQLite e SequentialExecutor (a própria UI avisa). Em produção: Postgres como metadata DB, LocalExecutor ou Celery, warehouse com múltiplos escritores no lugar do DuckDB e segredos em secret backend. Isto não foi implementado; o `schedule` mensal já está implementado (ver Agendamento).
- **Idempotência.** Toda camada usa `CREATE OR REPLACE`; rodar duas vezes dá as mesmas contagens (teste automatizado). O download da SSP usa cache por tamanho e Last-Modified.
- **Descarte na raw: desvio consciente do padrão da aula (raw fiel + quarentena).** A aula guarda tudo na raw e manda o que não presta para quarentena. Aqui a raw só grava BO da capital (`S.PAULO`) com localização utilizável (nulos, `NULL`, zero, não numéricos ou fora da caixa de São Paulo ficam de fora; regra única `raw.localizado`). Motivos: o produto é por hexágono, então linha sem coordenada não tem uso; há minimização LGPD (não carregar o que não será usado); e a rastreabilidade fica em `raw.ingest_log`, que conta por aba linhas lidas, da capital e descartadas. É decisão do dono do produto. Custo: mudar a regra exige reler o xlsx, que fica em cache (`data/downloads`, cerca de 1 GB). Silver e gold teriam as mesmas contagens sem o descarte, porque a silver já descartava essas linhas.
- **Flags de qualidade que sinalizam, não corrigem.** A bronze marca data ausente, data fora do intervalo (antes de 2000 ou depois do fim do ano do arquivo, regra determinística que não depende do dia da execução) e hora ausente. A silver descarta só as flags bloqueantes de data; hora ausente não bloqueia (período `indefinido`). O relatório de qualidade mede cada flag e o que foi removido por etapa.
- **LGPD por desenho.** `LOGRADOURO` e `NUMERO_LOGRADOURO` nem são lidos; a amostra versionada também não os tem. A coordenada só vive até a bronze, para calcular o H3. Testes automatizados cobrem as duas regras.
- **Filtro da capital por igualdade exata** (`S.PAULO`, depois de tirar espaços das pontas: 2022 traz texto preenchido), porque existe o município `PAULO DE FARIA`.
- **Histórico multi-ano.** A DAG ingere por padrão todos os anos do índice (`anos=todos`). A raw lê aba por aba e anexa, então o pico de memória não cresce com o nº de anos. Os layouts diferem (2022 usa `CIDADE` e `DESCR_PERIODO`): um mapa pequeno de nomes (`ALIAS`) harmoniza; coluna essencial ausente ignora a aba com motivo em `raw.ingest_log`, nunca em silêncio. Só se leem as colunas que alguma camada usa.
- **Deduplicação em duas etapas.** A bronze faz só a dedup técnica (linha idêntica, como na aula: fica a do arquivo mais recente). A dedup de negócio (o mesmo BO x natureza em arquivos de anos diferentes: fica a versão do arquivo mais recente; repetição dentro de um arquivo permanece) é regra da silver e roda antes do filtro de flags.
- **Perfilamento da raw.** A task `qualidade` grava no `qualidade.json` o perfil da raw (nulos, cardinalidade, top 5 das categóricas, menor e maior data), em SQL, antes de qualquer limpeza (seção 5).
- **Agendamento.** A DAG roda todo mês (`@monthly`, a SSP atualiza mensalmente) com `catchup=False`, `max_active_runs=1` (um escritor no DuckDB), `retries=1` e espera de 2 minutos; continua disparável à mão com params.
- **Duas janelas de índice.** `indice_atencao` (90 dias) define o `nivel_atencao` da gold e o top N da IA; `indice_atencao_12m` (365 dias) é a base do `score` da semente do MVP. As duas são relativas à maior data de BO da silver, nunca à data de hoje.
- **Linha do tempo na gold.** `serie_mensal_hexagono` é uma grade densa (hexágono x mês, zeros incluídos) com total de BOs e furto/roubo (o que a trimestral agrega); `atencao_trimestral_hexagono` guarda o nível de atenção por trimestre; `atencao_hexagono` segue sendo o estado atual.
- **Relatos de moradores são fictícios no pipeline.** 150 relatos gerados com seed fixa (datas dentro das janelas de 90 dias e 12 meses do dado real, em 14 hexágonos reais da gold) passam pelas mesmas camadas e são cruzados na gold. Os pontos que moradores criam dentro do MVP ficam no banco do app e não voltam ao pipeline; trocar a fonte fica como evolução.

## 4. Dicionário de dados

Tipos, contagens e exemplos vêm do DuckDB real (`DESCRIBE`), gerados por `relatorio/dicionario.py`. Os arquivos completos estão em `docs/dicionario_de_dados.md` e `docs/dicionario_<camada>.md`. Resumo das tabelas:

{{tabela_resumo}}

{{dicionario}}

## 5. Evidências da execução

Execução real em {{data_exec}}, DAG `zonari_bo_h3`, run `{{run_id}}` (dado real SSP-SP, todos os anos do índice: {{anos}}), todas as {{n_tasks}} tasks em `success`; prints, log e consulta são desse run. Airflow 2.10.5, duckdb 1.1.3 e pandas 2.1.4 no container. Runs anteriores: `evidencias/historico_execucoes.md`.

![Lista de DAGs no Airflow](../evidencias/prints/01_lista_dags.png)
![Grid da DAG: run {{run_id}} verde, as {{n_tasks}} tasks em success](../evidencias/prints/02_grid_run_{{run_id}}.png)

O cabeçalho do Airflow mostra "Next Run ID" 2026-11-01, a data lógica do intervalo; a execução agendada ocorre no fim do intervalo, em 2026-12-01 (`start_date` 2026-11-01, `@monthly`).

![Log real da task raw_ssp do run {{run_id}} (texto em evidencias/log_raw_ssp.txt): dez abas (2022 a 2026), linhas lidas e da capital por aba](../evidencias/prints/04_log_raw_ssp.png)

Duração por task do run `{{run_id}}` (`airflow tasks states-for-dag-run`, `evidencias/{{arq_exec}}`):

{{tabela_duracao}}

{{duracao_nota}}

Dados carregados: consulta DuckDB feita depois da execução (`scripts/consulta_camadas.py`, saída em `evidencias/consulta_camadas.txt`).

![Consulta DuckDB: linhas por tabela, níveis de atenção e top 10 hexágonos](../evidencias/prints/05_consulta_camadas.png)

### Cobertura temporal e linhas por ano

Cobertura da silver (`data_ocorrencia`): {{cobertura}}. A linha do tempo da gold vai de 2022-01 até o último mês completo da fonte. DuckDB no disco: {{duckdb_mb}} MB.

{{tabela_arquivos}}

{{tabela_ano_fato}}

Fato anterior a 2022 (BO registrado depois) fica na silver, fora da série mensal.

### Qualidade (`qualidade.json`, todos os anos)

Sem localização (coluna `sem localização` da tabela por arquivo acima), descartados na raw e só contados em `raw.ingest_log`: {{sem_loc}} de {{capital}} BOs da capital ({{pct_sem}}%).

Dedup técnica na bronze: {{dedup_tecnica}} linhas. Dedup de negócio na silver: {{dedup_negocio}} linhas. Descartadas na silver por flag bloqueante de data: {{descartadas}}; a silver mantém {{silver_bo}} BOs. Percentuais por flag: seção 4 ("Flags de qualidade"); hora ausente ({{pct_hora}}%) não bloqueia.

Grão da bronze: linha = BO x natureza. O `bo_id` (`nome_delegacia`, `num_bo` e `ano_bo` inteiro, unidos por barra vertical) identifica o BO e repete entre as naturezas dele: {{bo_distintos}} BOs em {{bo_linhas}} linhas.

Hexágonos por nível de atenção: {{niveis}}.

### Top 10 hexágonos (H3 res 9, sem endereço)

O bairro é só rótulo de região (moda do `BAIRRO` dos BOs do hexágono).

{{tabela_top10}}

### Perfil da raw e consumo pela GenAI

Perfil da raw (`qualidade.json`, chave `perfil_raw`, calculado em SQL antes de limpar): nulos e valores distintos por coluna e top 5 das categóricas. Datas de ocorrência de {{perfil_datas}} (a menor é erro de digitação e cai em `flag_data_fora_intervalo`).

{{tabela_perfil}}

Cruzamento com os relatos fictícios: {{relatos_90d}} relatos na janela de 90 dias, em {{hex_relatos}} hexágonos.

Semente do MVP (task `exportar_app`): {{semente}}.

Prova de consumo pela IA Generativa (`evidencias/consumo_genai.txt`): os dez JSONs exportados foram lidos e validados com o schema real da GenAI (`Hexagono` do `zonari_ia`, anonimização, regras de moderação e montagem do prompt, sem chamar o LLM): {{consumo_genai}}.

Testes automatizados (`evidencias/testes.txt`): {{testes}}.

## 6. Como rodar

Código e documentação:

[https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Dados](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Dados)

```
cd Entregaveis/Dados
docker compose up -d --build                 # UI em http://localhost:8080
docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt
docker compose exec airflow airflow dags unpause zonari_bo_h3
docker compose exec airflow airflow dags trigger zonari_bo_h3 -c '{"fonte":"ssp","anos":"todos"}'
docker compose exec airflow airflow dags trigger zonari_bo_h3 -c '{"fonte":"amostra"}'
```

Sem Airflow (Python 3.12 no container, 3.13 local; `PYTHONUTF8=1` no Windows): `python -m venv .venv`, instalar `requirements.txt` e rodar `ZONARI_FONTE=amostra python -m zonari_dados` (todas as etapas; em PowerShell, `$env:ZONARI_FONTE="amostra"`) e `python -m pytest -v`. Resultado do dado real em `data/`, da amostra em `data/amostra/`. No Windows o Airflow não roda nativo: use Docker.

## 7. Limitações reais

- Os relatos de moradores no pipeline são fictícios (150 linhas geradas); os pontos reais do MVP não alimentam o pipeline.
- Cerca de {{pct_sem}}% dos BOs da capital não têm coordenada utilizável (ausente, zero ou fora de São Paulo): são descartados na raw (só contados em `raw.ingest_log`) e não existem em nenhuma camada; a cobertura por hexágono é subestimada e enviesada para onde o registro traz coordenada. Mudar essa regra exige reler o xlsx (cache local).
- Hora ausente em {{pct_hora}}% dos BOs: viram período `indefinido`.
- Pico de memória de {{ram_pico}} (`docker stats`) no container durante `raw_ssp` (o calamine carrega a aba inteira; a leitura é aba por aba, então não cresce com os anos); o Docker Desktop precisa de pelo menos 6 GiB.
- O último mês e o último trimestre da fonte podem estar subestimados (BOs registrados depois); fatos anteriores a 2022 ficam fora da linha do tempo.
- A regra de data (fato não pode ser posterior ao fim do ano do arquivo) assume planilhas por ano de registro.
- O histórico completo tem cerca de 1 GB em cache ({{n_anos}} downloads de cerca de {{xlsx_mb}} MB na 1ª execução).
- `airflow.db` e logs ficam no filesystem do container: `docker compose down` zera o histórico de execuções (os dados em `data/` persistem). Por isso as evidências foram capturadas logo após a execução.
- Versões diferentes: o container usa duckdb 1.1.3 e pandas 2.1.4 (constraint oficial do Airflow 2.10.5); localmente `requirements.txt` fixa duckdb 2.0.0. O SQL usado é comum às duas.
- Índice e nível de atenção são relativos (quantis) e medem registros, não risco.
