## 1. Problema e ODS 11

O Zonari (MVP do CitizenTech) quer mostrar ao morador onde há mais registros de ocorrência na cidade, em uma unidade espacial pequena e sem expor ninguém. A fonte pública mais completa é a base de boletins de ocorrência da SSP-SP: um xlsx de cerca de {{xlsx_mb}} MB por ano ({{anos}}, {{n_anos}} arquivos, {{linhas_lidas}} linhas no estado inteiro), com layouts diferentes entre anos, coordenadas sujas e campo de endereço. O MVP precisa de histórico para mostrar a evolução de cada região numa linha do tempo. Como está, o dado não serve ao mapa nem à IA Generativa do projeto.

Este pipeline transforma esse bruto em tabelas confiáveis por hexágono H3 (resolução 9), com qualidade medida e privacidade garantida por construção. Ele apoia o ODS 11 (cidades e comunidades sustentáveis, em particular espaços públicos seguros e informação aberta para o cidadão): transparência de dados públicos sem identificar pessoas ou endereços.

O dado de BO é registro de ocorrência, não medida de risco: o índice mostra onde há mais registros, não prevê crime. O vocabulário do produto é "atenção", nunca "perigo".

## 2. Arquitetura

![Arquitetura do pipeline: fontes, Airflow (Docker), camadas DuckDB e saídas](../docs/arquitetura.png)

Fluxo: o portal da SSP-SP (índice JSON e um xlsx por ano, todos descobertos pelo índice) e o CSV de relatos fictícios entram no Airflow (Docker, `airflow standalone`). A DAG `zonari_bo_h3` tem {{n_tasks}} tasks lineares (extrair, raw_ssp, raw_relatos, bronze, silver, gold, qualidade, exportar) que gravam em um único arquivo DuckDB, um schema por camada. Saem o relatório de qualidade (`qualidade.json`) e o export JSON dos hexágonos de maior atenção, no formato de entrada da IA Generativa (`aviso --arquivo`), que também serve ao MVP.

Pontos de LGPD no diagrama: `LOGRADOURO` e `NUMERO_LOGRADOURO` nunca entram; latitude e longitude existem só até a bronze; da silver em diante só H3 res 9 (hexágono menor que um bairro).

## 3. Decisões

- **ELT em camadas (medalhão).** Raw guarda o dado como veio (tudo VARCHAR + linhagem), bronze tipa e sinaliza, silver filtra e anonimiza, gold agrega. Cada camada é reconstruível da anterior e auditável por contagem.
- **DuckDB.** Um arquivo, SQL analítico, lê e agrega centenas de milhares de linhas em segundos ({{dur_gold}} s a gold) sem servidor. Em contrapartida admite um escritor por vez, por isso as tasks são lineares.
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

{{tabela_resumo}}

{{dicionario}}

## 5. Evidências da execução

Execução real em 2026-11-10, DAG `zonari_bo_h3`, run `ssp_todos_2` (dado real SSP-SP, todos os anos do índice: {{anos}}), todas as tasks em `success`. Airflow 2.10.5, duckdb 1.1.3 e pandas 2.1.4 no container.

![Lista de DAGs no Airflow](../evidencias/prints/01_lista_dags.png)

![Grid da DAG: run ssp_todos_2 verde (4 min 49 s); a coluna vermelha é o ssp_todos_1, que falhou por queda de conexão com a SSP e foi corrigido](../evidencias/prints/02_grid_run_ssp_todos_2.png)

![Graph view da DAG: oito tasks em sequência, todas success](../evidencias/prints/03_graph_dag.png)

![Log da task raw_ssp: dez abas (2022 a 2026), linhas lidas e da capital por aba](../evidencias/prints/04_log_raw_ssp.png)

Duração por task do run `ssp_todos_2` (`airflow tasks states-for-dag-run`, `evidencias/execucao_2026-11-10.md`):

{{tabela_duracao}}

{{duracao_nota}}

Dados carregados: consulta DuckDB feita depois da execução (`scripts/consulta_camadas.py`, saída em `evidencias/consulta_camadas.txt`).

![Consulta DuckDB: linhas por tabela, níveis de atenção e top 10 hexágonos](../evidencias/prints/05_consulta_camadas.png)

### Cobertura temporal e linhas por ano

Cobertura da silver (`data_ocorrencia`): {{cobertura}}. A linha do tempo da gold vai de 2022-01 até o último mês completo da fonte. Pico de memória do container: {{ram_pico}} (oscila por aba, não cresce com os anos).

{{tabela_arquivos}}

{{tabela_ano_fato}}

Fato anterior a 2022 (BO registrado depois) fica na silver, fora da série mensal.

### Qualidade (`qualidade.json`, todos os anos)

Dedup técnica na bronze: {{dedup}} linhas removidas. Descartadas na silver por flag bloqueante: {{descartadas}} ({{pct_desc}}% da bronze); a silver mantém {{silver_bo}} BOs. Flags na bronze.ssp_bo:

{{tabela_flags}}

Hexágonos por nível de atenção: {{niveis}}.

### Top 10 hexágonos (H3 res 9, sem endereço)

O bairro é só rótulo de região (moda do `BAIRRO` dos BOs do hexágono).

{{tabela_top10}}

Grão da bronze: linha = BO x natureza. O `bo_id` (`nome_delegacia`, `num_bo` e `ano_bo` inteiro, unidos por barra vertical) identifica o BO e repete entre as naturezas dele: {{bo_distintos}} BOs em {{bo_linhas}} linhas.

Reexecução (`ssp_todos_3`, mesmo dado, com cache): o download foi pulado e as contagens das dez tabelas ficaram idênticas às do `ssp_todos_2` (`evidencias/execucao_2026-11-10.md`, seção "Histórico multi-ano").

Testes automatizados (`evidencias/testes.txt`): {{testes}}.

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
- Cerca de {{pct_desc}}% dos BOs da capital não têm coordenada utilizável (ausente, zero ou fora de São Paulo) e ficam fora da silver e da gold; a cobertura por hexágono é subestimada e enviesada para onde o registro traz coordenada.
- Hora ausente em {{pct_hora}}% dos BOs: viram período `indefinido`.
- Pico de memória de {{ram_pico}} no container durante `raw_ssp` (o calamine carrega a aba inteira; a leitura é aba por aba, então não cresce com os anos); o Docker Desktop precisa de pelo menos 6 GiB.
- O último mês e o último trimestre da fonte podem estar subestimados (BOs registrados depois); fatos anteriores a 2022 ficam fora da linha do tempo.
- Cada ano é um arquivo de cerca de 200 MB; o histórico completo tem cerca de 1 GB em cache e {{n_anos}} downloads na 1ª execução.
- `airflow.db` e logs ficam no filesystem do container: `docker compose down` zera o histórico de execuções (os dados em `data/` persistem). Por isso as evidências foram capturadas logo após a execução.
- Versões diferentes: o container usa duckdb 1.1.3 e pandas 2.1.4 (constraint oficial do Airflow 2.10.5); localmente `requirements.txt` fixa duckdb 2.0.0. O SQL usado é comum às duas.
- O Airflow standalone é de desenvolvimento (SQLite, SequentialExecutor); ver nota de produção na seção 3.
- Índice e nível de atenção são relativos (quantis) e medem registros, não risco.
