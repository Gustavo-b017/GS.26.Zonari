"""Camada gold: pronta para uso (MVP e IA). Vocabulário de atenção: níveis baixo/moderado/elevado, nunca 'perigo'."""
from . import config

# indice_atencao = BOs + relatos dos últimos 90 dias (data de referência = maior data de BO na silver);
# indice_atencao_12m = mesma soma em 365 dias (semente do app). nivel_atencao segue o índice de 90 dias.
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
    count(*) FILTER (WHERE data_ocorrencia > ref.d - 365) AS bos_12m,
    mode(bairro) AS bairro_principal
  FROM silver.ssp_bo, ref GROUP BY h3_r9),
r AS (
  SELECT h3_r9, count(*) AS total_relatos,
    count(*) FILTER (WHERE data_relato > ref.d - 90 AND data_relato <= ref.d) AS relatos_90d,
    count(*) FILTER (WHERE data_relato > ref.d - 365 AND data_relato <= ref.d) AS relatos_12m, mode(bairro) AS bairro_relatos
  FROM silver.relatos, ref GROUP BY h3_r9),
j AS (
  SELECT coalesce(b.h3_r9, r.h3_r9) AS h3_r9,
    coalesce(total_bos, 0) AS total_bos, coalesce(bos_furto, 0) AS bos_furto, coalesce(bos_roubo, 0) AS bos_roubo,
    coalesce(bos_contra_pessoa, 0) AS bos_contra_pessoa, coalesce(bos_outros, 0) AS bos_outros,
    coalesce(bos_madrugada, 0) AS bos_madrugada, coalesce(bos_manha, 0) AS bos_manha, coalesce(bos_tarde, 0) AS bos_tarde,
    coalesce(bos_noite, 0) AS bos_noite, coalesce(bos_periodo_indefinido, 0) AS bos_periodo_indefinido,
    coalesce(bos_90d, 0) AS bos_90d, coalesce(bos_30d, 0) AS bos_30d, coalesce(bos_12m, 0) AS bos_12m,
    coalesce(total_relatos, 0) AS total_relatos, coalesce(relatos_90d, 0) AS relatos_90d, coalesce(relatos_12m, 0) AS relatos_12m,
    coalesce(bairro_principal, bairro_relatos) AS bairro_principal,
    coalesce(bos_90d, 0) + coalesce(relatos_90d, 0) AS indice_atencao,
    coalesce(bos_12m, 0) + coalesce(relatos_12m, 0) AS indice_atencao_12m
  FROM b FULL JOIN r ON b.h3_r9 = r.h3_r9)
SELECT *, CASE WHEN indice_atencao = 0 THEN 'baixo'
  WHEN percent_rank() OVER (ORDER BY indice_atencao) >= 0.9 THEN 'elevado'
  WHEN percent_rank() OVER (ORDER BY indice_atencao) >= 0.5 THEN 'moderado' ELSE 'baixo' END AS nivel_atencao
FROM j
"""

# Linha do tempo: grade densa (todo hexágono x todo mês de jan do ano do arquivo mais antigo até o último mês da silver), meses
# sem BO = 0. Ocorrência anterior à janela (BO registrado anos depois do fato) fica fora da série, mas conta em atencao_hexagono.
# media_movel_3m = média de total_bos no mês e nos 2 anteriores (nos 2 primeiros meses, só os disponíveis).
# Meses parciais (o último, se a maior data da silver não é o fim do mês) ficam marcados em mes_parcial.
_SERIE = """
CREATE OR REPLACE TABLE gold.serie_mensal_hexagono AS
WITH lim AS (SELECT make_date((SELECT min(CAST(regexp_extract(_source_file, '[0-9]{4}') AS INTEGER)) FROM bronze.ssp_bo), 1, 1) AS d0,
  max(data_ocorrencia) AS d1 FROM silver.ssp_bo),
meses AS (SELECT strftime(m, '%Y-%m') AS ano_mes FROM lim,
  generate_series(date_trunc('month', d0), date_trunc('month', d1), INTERVAL 1 MONTH) AS t(m)),
hex AS (SELECT h3_r9 FROM silver.ssp_bo UNION SELECT h3_r9 FROM silver.relatos),
b AS (SELECT h3_r9, ano_mes, count(*) AS total_bos,
    count(*) FILTER (WHERE categoria = 'furto') AS bos_furto, count(*) FILTER (WHERE categoria = 'roubo') AS bos_roubo,
    count(*) FILTER (WHERE categoria = 'contra_pessoa') AS bos_contra_pessoa, count(*) FILTER (WHERE categoria = 'outros') AS bos_outros
  FROM silver.ssp_bo WHERE data_ocorrencia >= (SELECT d0 FROM lim) GROUP BY 1, 2),
r AS (SELECT h3_r9, ano_mes, count(*) AS total_relatos FROM silver.relatos WHERE data_relato >= (SELECT d0 FROM lim) GROUP BY 1, 2),
g AS (
  SELECT hex.h3_r9, meses.ano_mes,
    coalesce(b.total_bos, 0)::INTEGER AS total_bos, coalesce(b.bos_furto, 0)::INTEGER AS bos_furto,
    coalesce(b.bos_roubo, 0)::INTEGER AS bos_roubo, coalesce(b.bos_contra_pessoa, 0)::INTEGER AS bos_contra_pessoa,
    coalesce(b.bos_outros, 0)::INTEGER AS bos_outros, coalesce(r.total_relatos, 0)::INTEGER AS total_relatos
  FROM hex CROSS JOIN meses
  LEFT JOIN b ON b.h3_r9 = hex.h3_r9 AND b.ano_mes = meses.ano_mes
  LEFT JOIN r ON r.h3_r9 = hex.h3_r9 AND r.ano_mes = meses.ano_mes)
SELECT *,
  round(avg(total_bos) OVER (PARTITION BY h3_r9 ORDER BY ano_mes ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS media_movel_3m,
  lag(total_bos, 12) OVER (PARTITION BY h3_r9 ORDER BY ano_mes) AS bos_ano_anterior,
  round(100.0 * (total_bos - lag(total_bos, 12) OVER (PARTITION BY h3_r9 ORDER BY ano_mes))
        / nullif(lag(total_bos, 12) OVER (PARTITION BY h3_r9 ORDER BY ano_mes), 0), 1) AS var_ano_anterior_pct,
  ano_mes = (SELECT strftime(d1, '%Y-%m') FROM lim) AND (SELECT d1 FROM lim) < last_day((SELECT d1 FROM lim)) AS mes_parcial
FROM g
"""

# Nível de atenção por trimestre (mesma regra do estado atual, com o índice = BOs do trimestre): evolução do nível no tempo.
_TRIMESTRE = """
CREATE OR REPLACE TABLE gold.atencao_trimestral_hexagono AS
WITH lim AS (SELECT max(data_ocorrencia) AS d1 FROM silver.ssp_bo),
t AS (
  SELECT h3_r9, strftime(date_trunc('quarter', strptime(ano_mes, '%Y-%m')), '%Y') || '-T' || quarter(strptime(ano_mes, '%Y-%m')) AS trimestre,
    date_trunc('quarter', strptime(ano_mes, '%Y-%m')) AS ini, sum(total_bos) AS indice_atencao,
    sum(bos_furto) AS bos_furto, sum(bos_roubo) AS bos_roubo
  FROM gold.serie_mensal_hexagono GROUP BY ALL)
SELECT h3_r9, trimestre, indice_atencao::INTEGER AS indice_atencao, bos_furto::INTEGER AS bos_furto, bos_roubo::INTEGER AS bos_roubo,
  CASE WHEN indice_atencao = 0 THEN 'baixo'
    WHEN percent_rank() OVER (PARTITION BY trimestre ORDER BY indice_atencao) >= 0.9 THEN 'elevado'
    WHEN percent_rank() OVER (PARTITION BY trimestre ORDER BY indice_atencao) >= 0.5 THEN 'moderado' ELSE 'baixo' END AS nivel_atencao,
  (ini + INTERVAL 3 MONTH - INTERVAL 1 DAY) > (SELECT d1 FROM lim) AS trimestre_parcial
FROM t
"""


def construir() -> dict:
    con = config.conectar()
    con.execute(_ATENCAO)
    con.execute(_SERIE)
    con.execute(_TRIMESTRE)
    r = {t: con.execute(f"SELECT count(*) FROM gold.{t}").fetchone()[0]
         for t in ("atencao_hexagono", "serie_mensal_hexagono", "atencao_trimestral_hexagono")}
    con.close()
    return {f"gold.{k}": v for k, v in r.items()}
