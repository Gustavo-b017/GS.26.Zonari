# Zonari: Pipeline de Dados do MVP (Dados / Big Data)

Pipeline orquestrado (Airflow) que leva o dado bruto de boletins de ocorrência da SSP-SP até o dado pronto para uso: alimenta o mapa de atenção do MVP (hexágonos H3) e os modelos de IA (exporta os hexágonos no formato de entrada da IA Generativa).

```
SSP-SP (xlsx, público)  ─┐
                         ├─> extrair ─> raw ─> bronze ─> silver ─> gold ─> qualidade ─> exportar
Relatos FICTÍCIOS (csv) ─┘                                  (H3 res 9)    │                └─> data/exportacao/genai/*.json
                                                                          └─> gold.atencao_hexagono, serie_mensal_hexagono, atencao_trimestral_hexagono
```

Um único arquivo DuckDB, com um schema por camada (`raw`, `bronze`, `silver`, `gold`). Tasks lineares de propósito: o DuckDB aceita um escritor por vez.

## Como rodar

### Docker (Airflow 2.10.5, `airflow standalone`)

```bash
cd Entregaveis/Dados
docker compose up -d --build            # UI em http://localhost:8080
docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt   # senha do usuário admin (não commitar)
docker compose exec airflow airflow dags unpause zonari_bo_h3
docker compose exec airflow airflow dags trigger zonari_bo_h3 -c '{"fonte":"ssp","anos":"todos"}'      # dado real, todo o histórico (padrão)
docker compose exec airflow airflow dags trigger zonari_bo_h3 -c '{"fonte":"ssp","anos":"2024,2025"}'  # só alguns anos
docker compose exec airflow airflow dags trigger zonari_bo_h3 -c '{"fonte":"amostra"}'                # amostra, sem rede
```

A DAG tem os params `fonte` (`ssp`|`amostra`) e `anos` (`todos`, o padrão, ou lista como `2024,2025`); os padrões vêm de `ZONARI_FONTE` e `ZONARI_SSP_ANOS` (ver `.env.example`). `todos` = todos os anos do grupo "Dados criminais" do índice da SSP, descobertos a cada execução. Resultado do dado real em `data/`, da amostra em `data/amostra/`. No Windows o Airflow não roda nativo: use Docker.

### CLI (sem Airflow)

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt     # Linux/macOS: .venv/bin/pip
ZONARI_FONTE=amostra .venv/Scripts/python -m zonari_dados                 # todas as etapas
ZONARI_FONTE=ssp ZONARI_SSP_ANOS=2025 .venv/Scripts/python -m zonari_dados bronze silver   # etapas escolhidas
.venv/Scripts/python -m pytest                                            # só amostra, sem rede
```

## Camadas

| camada | o que faz |
|---|---|
| extrair | lê o índice oficial da SSP (anos descobertos dinamicamente, sem lista fixa), baixa `SPDadosCriminais_AAAA.xlsx` de cada ano com cache por arquivo (pula se tamanho e Last-Modified batem) e tenta de novo se o portal derruba a conexão |
| raw | lê cada aba (uma por vez; o pico de RAM não cresce com o nº de anos) com `python-calamine`, harmoniza os nomes de coluna entre anos (mapa `ALIAS` em `raw.py`), só as colunas usadas, só `S.PAULO` (igualdade exata, sem espaços nas pontas; lê também `NOME_DELEGACIA`, para o `bo_id`); tudo VARCHAR + `_source_file`, `_ingested_at`, `_row_id`; `raw.ingest_log` registra por aba linhas lidas x da capital, `status` e `motivo`. Aba sem coluna essencial é ignorada e registrada, nunca em silêncio; se nenhuma aba servir a task falha |
| bronze | tipagem (data ISO ou serial Excel, hora ISO ou fração do dia, lat/lon texto, `ano_bo` inteiro), `bo_id` = `nome_delegacia\|num_bo\|ano_bo`, flags `flag_*` (sinaliza, não resolve) e dedup técnica, inclusive entre anos (ver "Dedup entre anos"). Grão: linha = BO x natureza (`bo_id` identifica o BO e repete quando ele tem mais de uma natureza) |
| silver | descarta linhas com flag de data/coordenada, mapeia RUBRICA/NATUREZA para `furto`, `roubo`, `contra_pessoa`, `outros`, calcula período do dia e `h3_r9`; lat/lon somem aqui |
| gold | `atencao_hexagono` (estado atual: totais, categoria, período, 30/90 dias, relatos, `indice_atencao`, `nivel_atencao`), `serie_mensal_hexagono` (linha do tempo: hexágono x mês, grade densa com zeros, por categoria, média móvel de 3 meses e variação sobre o mesmo mês do ano anterior) e `atencao_trimestral_hexagono` (evolução do `nivel_atencao` por trimestre) |
| qualidade | `data/relatorios/qualidade.json`: contagens por camada, % de cada flag, removidos por etapa |
| exportar | top N hexágonos (padrão 10) em JSON no formato de `IA.Generativa/dados/` |

`indice_atencao` = BOs + relatos dos últimos 90 dias (relativos à maior data de BO). `nivel_atencao`: `elevado` no top 10% (percent_rank >= 0.9), `moderado` >= 0.5, `baixo` no resto e nos hexágonos sem ocorrência recente. Vocabulário de "atenção", nunca "perigo".

## Fontes

- **SSP-SP real**: dados criminais públicos (transparência), 2022 a 2026 (o índice não lista anos anteriores; 2026 é parcial, até set/2026). Execução completa: 5,6 milhões de linhas no estado, 2.263.870 da capital, cerca de 80% com coordenada utilizável (ver `evidencias/execucao_2026-11-10.md`, "Histórico multi-ano").
- **Relatos de moradores: FICTÍCIOS.** O MVP ainda não existe; `amostras/relatos_ficticios.csv` (150 linhas) é gerado por `scripts/gerar_relatos.py` com seed fixa, em coordenadas aproximadas de 14 bairros, sem dado pessoal. Passam por raw, bronze e silver (H3) e são cruzados na gold. Quando o MVP existir, esta fonte é trocada pela real.
- **Amostra**: `amostras/ssp_amostra_2022.xlsx` e `ssp_amostra_2025.xlsx` (cerca de 3 mil linhas da capital no total e algumas de outros municípios, com as abas e colunas de cada ano: os dois layouts), geradas por `scripts/gerar_amostra.py` (seed fixa) a partir dos arquivos reais.

## LGPD e segurança

- **Minimização desde a ingestão**: `LOGRADOURO` e `NUMERO_LOGRADOURO` nunca são lidos, então não existem em nenhuma camada (nem na raw). A amostra versionada também não os tem.
- **Coordenada só na bronze**, para calcular o H3. Da silver em diante só há a célula H3 res 9 (hexágono menor que bairro); nada reconstrói o ponto original.
- Sem credenciais no código nem no compose: as fontes são públicas e a configuração é por variável de ambiente.
- Os exports usam rótulo de região (bairro mais frequente) e relatos sem dado pessoal.

## Decisões e limitações

- A capital é filtrada na raw (igualdade exata, pois existe `PAULO DE FARIA`); a raw, portanto, não contém os outros municípios (o `ingest_log` conta quantas linhas foram lidas).
- Cerca de 20% dos BOs da capital não têm coordenada válida (`0`, texto `NULL` ou fora da caixa de SP) e ficam fora da silver/gold. A cobertura por hexágono é subestimada e enviesada para onde o registro traz coordenada.
- `hora` ausente em cerca de 33% dos BOs: viram período `indefinido`.
- Pico de memória medido com os 5 anos: 4,4 GiB no container durante `raw_ssp` (o calamine carrega a aba inteira, uma por vez; oscila entre 3,2 e 4,4 GiB e não cresce com o nº de anos); o Docker Desktop precisa de pelo menos 6 GiB. DuckDB final: cerca de 283 MB; download inicial: cerca de 1 GB (5 xlsx).
- Dedup entre anos (bronze): a mesma linha em dois arquivos fica a do arquivo mais recente; o mesmo (delegacia, `num_bo`, `ano_bo`, rubrica, natureza) em mais de um arquivo fica só no mais recente; repetição dentro de um arquivo permanece (linha = BO x natureza). Na prática quase nada repete entre anos (as planilhas são por ano de registro): 30 linhas removidas no total.
- Layouts diferem entre anos (2022: `CIDADE`, `DESCR_PERIODO`, texto com espaços à direita); `raw.py` harmoniza por `ALIAS`. Aba sem coluna essencial é ignorada e registrada em `raw.ingest_log` (`status`, `motivo`); nenhuma foi ignorada nos 5 anos.
- Linha do tempo: a série mensal começa em jan do ano do arquivo mais antigo; fatos anteriores (BO registrado depois) ficam fora dela. O último mês/trimestre da fonte pode estar subestimado.
- Versões no container seguem a constraint oficial do Airflow 2.10.5 (duckdb 1.1.3, pandas 2.1.4); localmente `requirements.txt` fixa versões mais novas. O SQL usado é comum às duas.
- `airflow.db` e logs ficam no filesystem do container: `docker compose down` zera o histórico de execuções (os dados em `data/` persistem).
- Dado de BO é registro de ocorrência, não medida de risco: o índice indica onde há mais registros, não prevê crime.
- **Produção** (não implementado): trocar `standalone` por Postgres como metadata DB + LocalExecutor/Celery, DuckDB por warehouse com múltiplos escritores, `schedule` mensal e segredos via secret backend.

## Evidência

`evidencias/testes.txt` (pytest) e `evidencias/execucao_2026-11-10.md` (execução real: durações, contagens por camada e por ano, cobertura temporal, qualidade, top 10 hexágonos e a reexecução com cache, que reproduz as mesmas contagens; a seção "Histórico multi-ano" é a vigente).

## Documentação e entregáveis

- **Diagrama de arquitetura**: `docs/arquitetura.png` (gerado por `relatorio/diagrama.py`).
- **Dicionário de dados** (colunas e tipos extraídos do DuckDB real, grão, chaves, flags, `nivel_atencao`, categorias): `docs/dicionario_de_dados.md` (índice e regras) e um arquivo por camada, `docs/dicionario_raw.md`, `dicionario_bronze.md`, `dicionario_silver.md`, `dicionario_gold.md` (gerados por `relatorio/dicionario.py`).
- **Prints da execução** (Airflow 2.10.5): `evidencias/prints/01_lista_dags.png`, `02_grid_run_ssp_todos_2.png`, `03_graph_dag.png`, `04_log_raw_ssp.png`, `05_consulta_camadas.png` (saída em texto: `evidencias/consulta_camadas.txt`, de `scripts/consulta_camadas.py`).
- **PDF único** (capa, problema e ODS 11, arquitetura, decisões, dicionário, evidências, como rodar, limitações): `relatorio/relatorio.pdf`.

```bash
.venv/Scripts/pip install -r relatorio/requirements.txt
.venv/Scripts/python relatorio/diagrama.py && .venv/Scripts/python relatorio/dicionario.py   # precisa de data/zonari.duckdb (execução real)
.venv/Scripts/python scripts/consulta_camadas.py evidencias/consulta_camadas.txt && .venv/Scripts/python relatorio/consulta_png.py
.venv/Scripts/python relatorio/gerar.py                                                      # relatorio.md + relatorio.pdf
```

```mermaid
flowchart LR
  SSP["Portal SSP-SP<br/>índice JSON + xlsx"] --> AF
  REL["Relatos FICTÍCIOS<br/>CSV"] --> AF
  subgraph AF["Airflow 2.10.5 (Docker, standalone), DAG zonari_bo_h3"]
    direction LR
    T["extrair, raw_ssp, raw_relatos, bronze, silver, gold, qualidade, exportar"]
  end
  AF --> DB
  subgraph DB["DuckDB único: data/zonari.duckdb"]
    direction LR
    RAW["raw<br/>sem rua/número"] --> BRZ["bronze<br/>lat/lon só até aqui"] --> SLV["silver<br/>só H3 res 9"] --> GLD["gold<br/>só H3 res 9"]
  end
  DB --> Q["qualidade.json"]
  GLD --> EXP["export JSON top N"]
  EXP --> GENAI["IA Generativa<br/>aviso --arquivo"]
  GLD --> MVP["MVP: mapa de atenção"]
```
