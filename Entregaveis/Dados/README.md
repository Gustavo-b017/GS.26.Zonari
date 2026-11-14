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

A DAG tem os params `fonte` (`ssp`|`amostra`) e `anos` (`todos`, o padrão, ou lista como `2024,2025`); os padrões vêm de `ZONARI_FONTE` e `ZONARI_SSP_ANOS` (ver `.env.example`). `todos` = todos os anos do grupo "Dados criminais" do índice da SSP, descobertos a cada execução. No Windows o Airflow não roda nativo: use Docker.

Resultado do dado real em `data/`, da amostra em `data/amostra/`. A DAG roda sozinha todo mês (`@monthly`, `catchup=False`, `max_active_runs=1`, `retries=1` com espera de 2 min); o primeiro run agendado é em 2026-12-01 e o disparo manual com params continua valendo.

### CLI (sem Airflow)

Python testado: 3.12 no container (imagem `apache/airflow:2.10.5-python3.12`) e 3.13 localmente. Venv local exige Python >= 3.12 (`numpy==2.5.4` não instala em 3.11; testado com 3.12 e 3.13). Use `PYTHONUTF8=1` no Windows (acentos na saída e nos arquivos).

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt     # Linux/macOS: .venv/bin/pip
export PYTHONUTF8=1
ZONARI_FONTE=amostra .venv/Scripts/python -m zonari_dados                 # todas as etapas
ZONARI_FONTE=ssp ZONARI_SSP_ANOS=2025 .venv/Scripts/python -m zonari_dados bronze silver   # etapas escolhidas
.venv/Scripts/python -m pytest -v | tee evidencias/testes.txt            # só amostra, sem rede; gera a evidência de testes
```

PowerShell (as variáveis de ambiente não usam o prefixo `VAR=cmd` do bash):

```powershell
$env:PYTHONUTF8 = "1"
$env:ZONARI_FONTE = "amostra"; .venv\Scripts\python -m zonari_dados                 # todas as etapas
$env:ZONARI_FONTE = "ssp"; $env:ZONARI_SSP_ANOS = "2025"; .venv\Scripts\python -m zonari_dados bronze silver
.venv\Scripts\python -m pytest -v | Tee-Object evidencias\testes.txt
```

## Camadas

| camada | o que faz |
|---|---|
| extrair | lê o índice oficial da SSP (anos descobertos dinamicamente, sem lista fixa), baixa `SPDadosCriminais_AAAA.xlsx` de cada ano com cache por arquivo (pula se tamanho e Last-Modified batem) e tenta de novo se o portal derruba a conexão |
| raw | lê cada aba (uma por vez; o pico de RAM não cresce com o nº de anos) com `python-calamine`, harmoniza os nomes de coluna entre anos (mapa `ALIAS` em `raw.py`), lê só as 12 colunas que alguma camada usa (inclui `NOME_DELEGACIA`, para o `bo_id`), só `S.PAULO` (igualdade exata, sem espaços nas pontas) e só com localização utilizável (`raw.localizado`: lat/lon numéricos dentro da caixa de SP; o resto é descartado e só contado); tudo VARCHAR + `_source_file`, `_ingested_at`, `_row_id`; `raw.ingest_log` registra por aba linhas lidas, da capital, descartadas sem localização (`linhas_sem_localizacao`), `status` e `motivo`. Aba sem coluna essencial é ignorada e registrada, nunca em silêncio; se nenhuma aba servir a task falha |
| bronze | tipagem (data ISO ou serial Excel, hora ISO ou fração do dia, lat/lon texto, `ano_bo` inteiro), `bo_id` = `nome_delegacia\|num_bo\|ano_bo`, flags `flag_*` (sinaliza, não resolve) e só a dedup técnica (linha idêntica, como na aula). `flag_data_fora_intervalo` = antes de 2000 ou depois do fim do ano do arquivo: regra determinística, não depende do dia da execução (a planilha é por ano de registro, o fato não pode ser posterior). Grão: linha = BO x natureza (`bo_id` identifica o BO e repete quando ele tem mais de uma natureza) |
| silver | dedup de negócio (mesmo `nome_delegacia`, `num_bo`, `ano_bo`, rubrica e natureza em mais de um arquivo: fica só o do arquivo mais recente; repetição dentro de um arquivo permanece), descarta linhas com flag de data, mapeia RUBRICA/NATUREZA para `furto`, `roubo`, `contra_pessoa`, `outros`, calcula período do dia e `h3_r9`; lat/lon somem aqui |
| gold | `atencao_hexagono` (estado atual: totais, categoria, período, 30/90 dias, relatos, `indice_atencao`, `nivel_atencao`), `serie_mensal_hexagono` (linha do tempo: hexágono x mês, grade densa com zeros, por categoria, média móvel de 3 meses e variação sobre o mesmo mês do ano anterior) e `atencao_trimestral_hexagono` (evolução do `nivel_atencao` por trimestre) |
| qualidade | `data/relatorios/qualidade.json`: `perfil_raw` (nulos e cardinalidade por coluna, top 5 de `rubrica`, `natureza_apurada`, `bairro`, `desc_periodo`, menor e maior data), contagens por camada, % de cada flag, removidos por etapa (dedup técnica, dedup de negócio, flags), `sem_localizacao`, `raw_ingest_log` por aba e `relatos_gold` |
| exportar | top N hexágonos (padrão 10) em JSON no formato de `IA.Generativa/dados/` |
| exportar_app | CSV da semente do mapa do MVP: `data/exportacao/app/hexagonos.csv` (uma linha por hexágono com `indice_atencao_12m > 0`; colunas `h3,score,nivel_atencao,bos_12m,bos_furto,bos_roubo,bos_contra_pessoa,bos_outros,total_relatos,bairro`; `score` = percent_rank de `indice_atencao_12m` (BOs + relatos em 365 dias) sobre todos os hexágonos, 4 casas, 0..1; `nivel_atencao` pelos mesmos cortes sobre esse score; `bos_*` na mesma janela de 12 meses). Sem logradouro, número nem lat/lon. Task final da DAG |

Alimenta o MVP: `app/backend/seed/hexagonos.csv` é cópia da saída de `exportar_app`. Hoje vem da execução com `ZONARI_FONTE=amostra` (285 hexágonos), porque o portal da SSP estava fora do ar em 11/11/2026; trocar pela execução com `ZONARI_FONTE=ssp` (ver `docs/engineering/pending/`). Regerar e recopiar quando a gold mudar.

`indice_atencao` = BOs + relatos dos últimos 90 dias (relativos à maior data de BO); `indice_atencao_12m` = o mesmo em 365 dias (semente do app; as colunas de 90 dias continuam na gold). `nivel_atencao`: `elevado` no top 10% (percent_rank >= 0.9), `moderado` >= 0.5, `baixo` no resto e nos hexágonos sem ocorrência recente. Vocabulário de "atenção", nunca "perigo".

## Fontes

- **SSP-SP real**: dados criminais públicos (transparência), 2022 a 2026 (o índice não lista anos anteriores; 2026 é parcial, até set/2026). Execução completa: 5.607.730 linhas no estado, 2.263.870 da capital, dos quais 429.929 (19%) sem coordenada utilizável foram descartados na raw e 1.833.941 entraram (ver `evidencias/execucao_2026-11-10.md`).
- **Relatos de moradores: FICTÍCIOS.** O MVP ainda não existe; `amostras/relatos_ficticios.csv` (150 linhas) é gerado por `scripts/gerar_relatos.py` com seed fixa, em 14 hexágonos H3 reais da gold (coordenada do centro com ruído de cerca de 40 m), sem dado pessoal. As datas ficam na janela de 90 dias do dado real (100 relatos de 2026-06-01 a 2026-09-30) e da amostra de testes (50 de 2025-10 a 2025-12), senão `relatos_90d` seria 0. Passam por raw, bronze e silver (H3) e são cruzados na gold (84 relatos na janela, em 14 hexágonos). Quando o MVP existir, esta fonte é trocada pela real.
- **Amostra**: `amostras/ssp_amostra_2022.xlsx` e `ssp_amostra_2025.xlsx` (cerca de 3 mil linhas da capital no total e algumas de outros municípios, com as abas e colunas de cada ano: os dois layouts), geradas por `scripts/gerar_amostra.py` (seed fixa) a partir dos arquivos reais.

## LGPD e segurança

- **Minimização desde a ingestão**: `LOGRADOURO` e `NUMERO_LOGRADOURO` nunca são lidos, então não existem em nenhuma camada (nem na raw). A amostra versionada também não os tem.
- **Coordenada só na bronze**, para calcular o H3. Da silver em diante só há a célula H3 res 9 (hexágono menor que bairro); nada reconstrói o ponto original.
- Sem credenciais no código nem no compose: as fontes são públicas e a configuração é por variável de ambiente.
- Os exports usam rótulo de região (bairro mais frequente) e relatos sem dado pessoal.

## Decisões e limitações

- **Descarte na raw: desvio consciente do padrão da aula (raw fiel + quarentena).** A raw só grava BO da capital (igualdade exata, pois existe `PAULO DE FARIA`) com coordenada válida (nula, `NULL`, `0`, não numérica ou fora da caixa de SP ficam de fora): cerca de 19% da capital (429.929 de 2.263.870). É decisão do dono do produto, com estes motivos: o produto é por hexágono e linha sem coordenada não tem uso; minimização LGPD; e a rastreabilidade fica em `raw.ingest_log` (lidas, capital e descartadas por aba) e em `qualidade.json`. Custo: mudar a regra exige reler o xlsx, que fica em cache (`data/downloads`, cerca de 1 GB). A cobertura por hexágono é subestimada e enviesada para onde o registro traz coordenada.
- **Dedup em duas etapas**: a bronze só remove linha idêntica (técnica); a silver faz a de negócio. Na prática quase nada repete entre anos (as planilhas são por ano de registro): 19 linhas técnicas e 3 de negócio no run vigente.
- **Determinismo**: nenhuma regra depende da data de execução. A janela de 90 dias usa a maior data de BO da silver, e `flag_data_fora_intervalo` usa o ano do arquivo.
- **Perfilamento da raw** no `qualidade.json` (`perfil_raw`): achados do run vigente em `evidencias/execucao_2026-11-10.md` (por exemplo, `desc_periodo` inutilizável: 53% da coluna é o texto `NULL` (971.254 de 1.833.941 linhas; são 75,8% dos 1.281.480 nulos e vazios) e uma data de ocorrência no ano 0202).
- **Agendamento**: `@monthly` (a SSP atualiza todo mês), `catchup=False`, `max_active_runs=1`, `retries=1` com espera de 2 min; disparável à mão com params. O primeiro run agendado é em 2026-12-01. O Airflow mostra em "Next Run" a data lógica do intervalo (2026-11-01, print 01); a execução ocorre no fim do intervalo (2026-12-01).
- `hora` ausente em cerca de 31% dos BOs: viram período `indefinido`.
- Pico de memória medido com os 5 anos: 4,20 GiB no container durante `raw_ssp` (o calamine carrega a aba inteira, uma por vez; linha de base de 1,86 GiB; nos runs do histórico, até 4,79 GiB); o Docker Desktop precisa de pelo menos 6 GiB. DuckDB final: 229 MB, estável entre execuções (a `raw_ssp` recria o arquivo a cada run); download inicial: cerca de 1 GB (5 xlsx).
- Layouts diferem entre anos (2022: `CIDADE`, `DESCR_PERIODO`, texto com espaços à direita); `raw.py` harmoniza por `ALIAS`. Aba sem coluna essencial é ignorada e registrada em `raw.ingest_log` (`status`, `motivo`); nenhuma foi ignorada nos 5 anos.
- Linha do tempo: a série mensal começa em jan do ano do arquivo mais antigo; fatos anteriores (BO registrado depois) ficam fora dela. O último mês/trimestre da fonte pode estar subestimado.
- Versões: Python 3.12 no container (imagem `apache/airflow:2.10.5-python3.12`) e 3.13 local. O container segue a constraint do Airflow 2.10.5 (duckdb 1.1.3, pandas 2.1.4); localmente `requirements.txt` fixa versões mais novas. O SQL usado é comum às duas.
- `airflow.db` e logs ficam no filesystem do container: `docker compose down` zera o histórico de execuções (os dados em `data/` persistem).
- Dado de BO é registro de ocorrência, não medida de risco: o índice indica onde há mais registros, não prevê crime.
- **Produção** (não implementado): trocar `standalone` por Postgres como metadata DB + LocalExecutor/Celery, DuckDB por warehouse com múltiplos escritores e segredos via secret backend.

## Evidência

- `evidencias/testes.txt`: `pytest -v` (só amostra).
- `evidencias/execucao_2026-11-10.md`: **só a execução vigente** (run `ssp_todos_7`): comandos, durações por task, pico de RAM, contagens por camada e por ano, diferenças em relação ao run anterior, descartes, qualidade, perfil da raw e top 10.
- `evidencias/historico_execucoes.md`: runs anteriores, decisões que nasceram deles e layouts encontrados.
- `evidencias/consumo_genai.txt`: os 10 JSONs exportados lidos e validados com o schema real da IA Generativa (`Hexagono`, anonimização, regras de moderação e prompt), sem chamar o LLM: 10/10 válidos.

## Documentação e entregáveis

- **Diagrama de arquitetura**: `docs/arquitetura.png` (gerado por `relatorio/diagrama.py`).
- **Dicionário de dados** (colunas e tipos extraídos do DuckDB real, grão, chaves, flags, `nivel_atencao`, categorias): `docs/dicionario_de_dados.md` (índice e regras) e um arquivo por camada, `docs/dicionario_raw.md`, `dicionario_bronze.md`, `dicionario_silver.md`, `dicionario_gold.md` (gerados por `relatorio/dicionario.py`).
- **Prints da execução** (Airflow 2.10.5): `evidencias/prints/01_lista_dags.png`, `02_grid_run_ssp_todos_7.png`, `03_graph_dag.png`, `04_log_raw_ssp.png`, `05_consulta_camadas.png` (saída em texto: `evidencias/consulta_camadas.txt`, de `scripts/consulta_camadas.py`).
- **PDF único** (capa, problema e ODS 11, arquitetura, decisões, dicionário, evidências, como rodar, limitações): `relatorio/relatorio.pdf` (cita o perfil da raw e a prova de consumo pela GenAI).

```bash
.venv/Scripts/pip install -r relatorio/requirements.txt
.venv/Scripts/python relatorio/diagrama.py && .venv/Scripts/python relatorio/dicionario.py   # precisa de data/zonari.duckdb (execução real)
.venv/Scripts/python scripts/consulta_camadas.py evidencias/consulta_camadas.txt && .venv/Scripts/python relatorio/consulta_png.py
.venv/Scripts/python relatorio/gerar.py                                                      # relatorio.pdf (capa com link clicável do repositório)
```

```mermaid
flowchart LR
  SSP["Portal SSP-SP<br/>índice JSON + xlsx"] --> AF
  REL["Relatos FICTÍCIOS<br/>CSV"] --> AF
  subgraph AF["Airflow 2.10.5 (Docker, standalone), DAG zonari_bo_h3"]
    direction LR
    T["extrair, raw_ssp, raw_relatos, bronze, silver, gold, qualidade, exportar, exportar_app"]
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

## Entrega
- Enviar: link do repositório (raiz) + `relatorio/relatorio.pdf` (diagrama de arquitetura e dicionário de dados).
- Onde: portal da disciplina (FIAP). Prazo: 19/11/2026 23h55. Mapa de status por pasta e fluxo: README raiz, seção "Gestão de entregas".
- Pacote: `python scripts/preparar_entrega.py Dados` (na raiz do repo) monta o pacote em `Pre.Entrega/Dados/` e recusa se faltar artefato. O PDF não é regerado de rotina (depende de dados brutos ausentes na máquina).
- Pendências: ver `docs/engineering/pending/2026-11-11-dados-ssp-completos.md`.
