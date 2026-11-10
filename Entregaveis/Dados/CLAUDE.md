# Entregaveis/Dados

Pipeline de dados do Zonari (disciplina Dados/Big Data): SSP-SP (BOs reais) + relatos FICTÍCIOS -> raw -> bronze -> silver (H3 res 9) -> gold -> qualidade -> exportar. DuckDB único (`data/zonari.duckdb`; amostra em `data/amostra/`), orquestrado por Airflow 2.10.5 em Docker. Como rodar e decisões: `README.md`. Evidências: `evidencias/`.

## Mapa

- `dags/zonari_bo_h3.py`: DAG linear de tasks finas; params `fonte`/`anos` (`todos`, padrão, ou `2024,2025`) viram env (`ZONARI_FONTE`, `ZONARI_SSP_ANOS`) dentro de cada task.
- `zonari_dados/` (uma função de entrada por camada; `python -m zonari_dados [etapa...]` roda a mesma cadeia sem Airflow):
  - `config.py`: caminhos/env; `saida()` separa `data/` (ssp) de `data/amostra/`.
  - `extrair.py`: índice SSP (grupo "Dados criminais"; anos descobertos a cada execução, `anos=todos` = todos) -> download com cache por ano (`.meta.json` com tamanho + Last-Modified), com retry (o portal derruba a conexão às vezes).
  - `raw.py`: calamine aba por aba (RAM não cresce com o nº de anos) -> VARCHAR + linhagem, anexa só `S.PAULO` (igualdade exata, após `strip`). Harmoniza layouts por `ALIAS` (2022: `CIDADE`, `DESCR_PERIODO`; 2022-2024 sem `DESCR_TIPOLOCAL`). Coluna essencial ausente -> aba `ignorada` em `raw.ingest_log` (`status`, `motivo`) e log `ERRO`; nenhuma aba válida -> falha.
  - `bronze.py`: tipagem, flags, dedup; única camada com lat/lon. Dedup entre anos: linha idêntica fica a do arquivo mais recente; mesma (delegacia, `num_bo`, `ano_bo`, rubrica, natureza) em mais de um arquivo fica só no mais recente; repetição dentro de um arquivo permanece. Grão = BO x natureza: `bo_id` (`nome_delegacia|num_bo|ano_bo`, ano inteiro) identifica o BO e repete entre as naturezas dele (465.264 BOs em 467.901 linhas no real); não usar como chave de linha (use `_row_id`).
  - `silver.py`: descarta flags bloqueantes, categoria, período, `h3_r9` (lib `h3`), sem lat/lon.
  - `gold.py`: `atencao_hexagono` (estado atual: índice 90d e nível por percent_rank), `serie_mensal_hexagono` (linha do tempo: grade densa hexágono x mês de jan do ano do arquivo mais antigo até a maior data da silver, zeros incluídos; por categoria, `media_movel_3m`, `bos_ano_anterior`, `var_ano_anterior_pct`, `mes_parcial`) e `atencao_trimestral_hexagono` (nível por trimestre, `trimestre_parcial`). Fato anterior à janela fica fora da série, mas conta em `atencao_hexagono`.
  - `qualidade.py`: `qualidade.json`. `exportar.py`: top N em JSON no formato de `IA.Generativa/dados/`.
- `scripts/gerar_amostra.py` e `gerar_relatos.py`: geram `amostras/` (seed fixa; `ssp_amostra_2022.xlsx` e `_2025.xlsx` com os dois layouts; sem LOGRADOURO/NUMERO).
- `relatorio/`: `diagrama.py` (docs/arquitetura.png), `dicionario.py` + `descricoes.py` (docs/dicionario_*.md a partir do DuckDB real; coluna nova sem descrição em `descricoes.py` quebra de propósito), `consulta_png.py`, `gerar.py` + `modelo.md` (relatorio.pdf com fpdf2; números vêm de `evidencias/`, `qualidade.json` e `docs/`). Dependências em `relatorio/requirements.txt`.
- `docs/`: diagrama e dicionário (gerados; regerar após mudar schema). `evidencias/prints/`: prints do Airflow (a UI é efêmera) e da consulta; `scripts/consulta_camadas.py`: contagens por camada e top 10 da gold.
- `tests/`: só amostra, sem rede, DuckDB em diretório temporário.

## O que quebra se mexer errado

- LGPD: `LOGRADOURO`/`NUMERO_LOGRADOURO` não podem entrar em nenhuma tabela; lat/lon não pode passar da bronze (testes cobrem). Adicionar coluna em `raw.COLUNAS_SSP` exige conferir isso.
- Filtro da capital é `== 'S.PAULO'` exato (existe `PAULO DE FARIA`), mas depois de `strip`: 2022 traz valores com espaços à direita. Abas `CAMPOS*`/`Campos da Tabela*` (caixa varia por ano) não são dados.
- DuckDB tem um escritor por vez: não paralelizar tasks que escrevem no arquivo.
- Datas/horas chegam do calamine como ISO (date/time) ou serial/fração do Excel; a bronze trata os dois. Mudar o parse muda as contagens da silver.
- Funções são idempotentes (`CREATE OR REPLACE`): rodar duas vezes dá as mesmas contagens (teste).
- Categorias do export são só `furto|roubo|outro` (schema da GenAI); `contra_pessoa` e `outros` viram `outro`. Sem vocabulário alarmista (teste nos relatos e no nome de referência).
- Container usa duckdb 1.1.3 / pandas 2.1.4 (constraint do Airflow); não usar recurso só de versões novas.
- `data/` é gitignorado (inclui os xlsx de ~200 MB por ano). Nunca commitar `standalone_admin_password.txt`.

## Mais

Contrato de entrada da IA: `Entregaveis/IA.Generativa/` (`zonari_ia/schemas.py`, branch `feat/ia-generativa` até o merge). H3 res 9 e versão da lib: `Entregaveis/Visão.Computacional/geo/`.
