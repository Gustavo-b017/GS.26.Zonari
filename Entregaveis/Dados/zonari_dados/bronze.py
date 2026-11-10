"""Camada bronze: tipagem + flags de qualidade (sinaliza, não resolve) + deduplicação TÉCNICA.
Única camada com lat/lon (só para calcular o H3 na silver); a raw já só traz BO com localização utilizável.

Dedup técnica (rn): linha idêntica (delegacia, num_bo, ano_bo, rubrica, natureza, data, hora, lat, lon, comparadas como texto,
sem regra de negócio) -> fica uma, a do arquivo mais recente. A dedup de negócio (mesmo BO x natureza em arquivos de anos
diferentes) é regra da silver.
flag_data_fora_intervalo: antes de 2000-01-01 ou depois do fim do ano do arquivo (a planilha é por ano de registro, o fato
não pode ser posterior ao registro). Determinística: não depende do dia da execução; arquivo sem ano no nome só usa o piso."""
from . import config

_SSP = """
CREATE OR REPLACE TABLE bronze.ssp_bo AS
WITH t AS (
  SELECT *,
    try_cast(data_ocorrencia_bo AS DATE) AS d_iso,
    try_cast(data_ocorrencia_bo AS DOUBLE) AS d_num,
    try_cast(hora_ocorrencia_bo AS TIME) AS h_iso,
    try_cast(hora_ocorrencia_bo AS DOUBLE) AS h_num,
    try_cast(latitude AS DOUBLE) AS lat, try_cast(longitude AS DOUBLE) AS lon,
    CAST(CAST(ano_bo AS DOUBLE) AS INTEGER) AS ano_bo_int,
    try_cast(regexp_extract(_source_file, '[0-9]{4}') AS INTEGER) AS ano_arquivo,
    row_number() OVER (PARTITION BY nome_delegacia, num_bo, ano_bo, rubrica, natureza_apurada, data_ocorrencia_bo,
        hora_ocorrencia_bo, latitude, longitude ORDER BY _source_file DESC, _row_id) AS rn
  FROM raw.ssp_bo),
u AS (
  SELECT *,
    coalesce(d_iso, CASE WHEN d_num BETWEEN 1 AND 80000 THEN DATE '1899-12-30' + CAST(floor(d_num) AS INTEGER) END) AS data_ocorrencia,
    coalesce(h_iso, CASE WHEN h_num >= 0 AND h_num < 1 THEN
        make_time(CAST(h_num*86400 AS INTEGER)//3600, CAST(h_num*86400 AS INTEGER)%3600//60, CAST(h_num*86400 AS INTEGER)%60) END) AS hora_ocorrencia
  FROM t WHERE rn = 1)
SELECT nome_delegacia || '|' || num_bo || '|' || ano_bo_int AS bo_id, nome_delegacia, num_bo, ano_bo_int AS ano_bo, bairro, rubrica, natureza_apurada,
  data_ocorrencia, hora_ocorrencia, lat AS latitude, lon AS longitude,
  data_ocorrencia IS NULL AS flag_data_ausente,
  data_ocorrencia IS NOT NULL AND (data_ocorrencia < DATE '2000-01-01' OR data_ocorrencia > make_date(coalesce(ano_arquivo, 9999), 12, 31)) AS flag_data_fora_intervalo,
  hora_ocorrencia IS NULL AS flag_hora_ausente,
  _source_file, _ingested_at, _row_id
FROM u
"""

_RELATOS = f"""
CREATE OR REPLACE TABLE bronze.relatos AS
WITH t AS (
  SELECT *, row_number() OVER (PARTITION BY relato_id ORDER BY _row_id) AS rn FROM raw.relatos)
SELECT relato_id, bairro, categoria, texto,
  try_cast(data AS DATE) AS data_relato,
  coalesce(try_cast(confirmacoes AS INTEGER), 0) AS confirmacoes,
  try_cast(latitude AS DOUBLE) AS latitude, try_cast(longitude AS DOUBLE) AS longitude,
  try_cast(data AS DATE) IS NULL AS flag_data_ausente,
  try_cast(latitude AS DOUBLE) IS NULL OR try_cast(longitude AS DOUBLE) IS NULL AS flag_coord_ausente,
  categoria IS NULL OR categoria NOT IN ('furto','roubo','golpe digital','iluminação','perturbação','outro') AS flag_categoria_invalida,
  texto IS NULL OR length(texto) < 10 AS flag_texto_curto,
  _source_file, _ingested_at, _row_id
FROM t WHERE rn = 1
"""


def transformar() -> dict:
    con = config.conectar()
    con.execute(_SSP)
    con.execute(_RELATOS)
    r = {t: con.execute(f"SELECT count(*) FROM bronze.{t}").fetchone()[0] for t in ("ssp_bo", "relatos")}
    con.close()
    return {f"bronze.{k}": v for k, v in r.items()}
