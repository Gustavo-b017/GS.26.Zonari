"""Camada gold: pronta para uso (MVP e IA). Vocabulário de atenção: níveis baixo/moderado/elevado, nunca 'perigo'."""
from . import config

# indice_atencao = BOs + relatos dos últimos 90 dias (data de referência = maior data de BO na silver)
_ATENCAO = """
CREATE OR REPLACE TABLE gold.atencao_hexagono AS
WITH ref AS (SELECT max(data_ocorrencia) AS d FROM silver.ssp_bo),
b AS (
  SELECT h3_r9, count(*) AS total_bos,
    count(*) FILTER (WHERE categoria = 'furto') AS bos_furto,
    count(*) FILTER (WHERE categoria = 'roubo') AS bos_roubo,
    count(*) FILTER (WHERE categoria = 'contra_pessoa') AS bos_contra_pessoa,
    count(*) FILTER (WHERE categoria = 'outros') AS bos_outros,
    count(*) FILTER (WHERE periodo = 'madrugada') AS bos_madrugada,
    count(*) FILTER (WHERE periodo = 'manha') AS bos_manha,
    count(*) FILTER (WHERE periodo = 'tarde') AS bos_tarde,
    count(*) FILTER (WHERE periodo = 'noite') AS bos_noite,
    count(*) FILTER (WHERE periodo = 'indefinido') AS bos_periodo_indefinido,
    count(*) FILTER (WHERE data_ocorrencia > ref.d - 90) AS bos_90d,
    count(*) FILTER (WHERE data_ocorrencia > ref.d - 30) AS bos_30d,
    mode(bairro) AS bairro_principal
  FROM silver.ssp_bo, ref GROUP BY h3_r9),
r AS (
  SELECT h3_r9, count(*) AS total_relatos,
    count(*) FILTER (WHERE data_relato > ref.d - 90) AS relatos_90d, mode(bairro) AS bairro_relatos
  FROM silver.relatos, ref GROUP BY h3_r9),
j AS (
  SELECT coalesce(b.h3_r9, r.h3_r9) AS h3_r9,
    coalesce(total_bos, 0) AS total_bos, coalesce(bos_furto, 0) AS bos_furto, coalesce(bos_roubo, 0) AS bos_roubo,
    coalesce(bos_contra_pessoa, 0) AS bos_contra_pessoa, coalesce(bos_outros, 0) AS bos_outros,
    coalesce(bos_madrugada, 0) AS bos_madrugada, coalesce(bos_manha, 0) AS bos_manha, coalesce(bos_tarde, 0) AS bos_tarde,
    coalesce(bos_noite, 0) AS bos_noite, coalesce(bos_periodo_indefinido, 0) AS bos_periodo_indefinido,
    coalesce(bos_90d, 0) AS bos_90d, coalesce(bos_30d, 0) AS bos_30d,
    coalesce(total_relatos, 0) AS total_relatos, coalesce(relatos_90d, 0) AS relatos_90d,
    coalesce(bairro_principal, bairro_relatos) AS bairro_principal,
    coalesce(bos_90d, 0) + coalesce(relatos_90d, 0) AS indice_atencao
  FROM b FULL JOIN r ON b.h3_r9 = r.h3_r9)
SELECT *, CASE WHEN indice_atencao = 0 THEN 'baixo'
  WHEN percent_rank() OVER (ORDER BY indice_atencao) >= 0.9 THEN 'elevado'
  WHEN percent_rank() OVER (ORDER BY indice_atencao) >= 0.5 THEN 'moderado' ELSE 'baixo' END AS nivel_atencao
FROM j
"""

_SERIE = """
CREATE OR REPLACE TABLE gold.serie_mensal_hexagono AS
SELECT h3_r9, ano_mes, sum(bos) AS total_bos, sum(relatos) AS total_relatos FROM (
  SELECT h3_r9, ano_mes, 1 AS bos, 0 AS relatos FROM silver.ssp_bo
  UNION ALL SELECT h3_r9, ano_mes, 0, 1 FROM silver.relatos)
GROUP BY h3_r9, ano_mes
"""


def construir() -> dict:
    con = config.conectar()
    con.execute(_ATENCAO)
    con.execute(_SERIE)
    r = {t: con.execute(f"SELECT count(*) FROM gold.{t}").fetchone()[0] for t in ("atencao_hexagono", "serie_mensal_hexagono")}
    con.close()
    return {f"gold.{k}": v for k, v in r.items()}
