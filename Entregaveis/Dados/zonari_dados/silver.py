"""Camada silver: dado confiável e sem coordenada. Só linhas sem flag bloqueante; lat/lon viram célula H3 res 9."""
import h3

from . import config

CATEGORIA = """CASE
  WHEN n LIKE 'furto%' OR r LIKE 'furto%' THEN 'furto'
  WHEN n LIKE 'roubo%' OR r LIKE 'roubo%' OR n LIKE 'latroc%' THEN 'roubo'
  WHEN n IN ('lesao corporal dolosa','homicidio doloso','tentativa de homicidio','estupro','estupro de vulneravel',
             'extorsao mediante sequestro','lesao corporal seguida de morte') THEN 'contra_pessoa'
  ELSE 'outros' END"""

PERIODO = """CASE WHEN hora_ocorrencia IS NULL THEN 'indefinido'
  WHEN hour(hora_ocorrencia) < 6 THEN 'madrugada' WHEN hour(hora_ocorrencia) < 12 THEN 'manha'
  WHEN hour(hora_ocorrencia) < 18 THEN 'tarde' ELSE 'noite' END"""


def _h3(con, fonte: str, chave: str) -> None:
    """Calcula h3_r9 em lote e deixa a tabela temporária tmp_h3(chave, h3_r9)."""
    df = con.execute(f"SELECT {chave} AS k, latitude, longitude FROM {fonte}").df()
    df["h3_r9"] = [h3.latlng_to_cell(a, o, config.H3_RES) for a, o in zip(df.latitude, df.longitude)]
    con.register("tmp_h3", df[["k", "h3_r9"]])


def transformar() -> dict:
    con = config.conectar()
    con.execute("CREATE OR REPLACE TEMP TABLE bo_ok AS SELECT * FROM bronze.ssp_bo WHERE NOT (flag_data_ausente OR "
                "flag_data_fora_intervalo OR flag_coord_ausente OR flag_coord_zero OR flag_coord_fora_sp)")
    _h3(con, "bo_ok", "_row_id")
    con.execute(f"""CREATE OR REPLACE TABLE silver.ssp_bo AS
      SELECT b.bo_id, b.data_ocorrencia, strftime(b.data_ocorrencia, '%Y-%m') AS ano_mes, {PERIODO} AS periodo,
        {CATEGORIA} AS categoria, upper(b.bairro) AS bairro, t.h3_r9
      FROM (SELECT *, strip_accents(lower(natureza_apurada)) AS n, strip_accents(lower(rubrica)) AS r FROM bo_ok) b
      JOIN tmp_h3 t ON t.k = b._row_id""")
    con.unregister("tmp_h3")
    con.execute("CREATE OR REPLACE TEMP TABLE rel_ok AS SELECT * FROM bronze.relatos WHERE NOT (flag_data_ausente OR "
                "flag_coord_ausente OR flag_categoria_invalida OR flag_texto_curto)")
    _h3(con, "rel_ok", "_row_id")
    con.execute("""CREATE OR REPLACE TABLE silver.relatos AS
      SELECT r.relato_id, r.data_relato, strftime(r.data_relato, '%Y-%m') AS ano_mes, r.categoria, upper(r.bairro) AS bairro,
        r.texto, r.confirmacoes, t.h3_r9
      FROM rel_ok r JOIN tmp_h3 t ON t.k = r._row_id""")
    r = {t: con.execute(f"SELECT count(*) FROM silver.{t}").fetchone()[0] for t in ("ssp_bo", "relatos")}
    con.close()
    return {f"silver.{k}": v for k, v in r.items()}
