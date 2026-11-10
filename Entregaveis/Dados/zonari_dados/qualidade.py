"""Relatório de qualidade: contagens por camada, % de cada flag e linhas removidas por etapa."""
import json

from . import config


def gerar() -> dict:
    con = config.conectar()

    def q(s):
        return con.execute(s).fetchone()[0]

    tabelas = [f"{s}.{t}" for s, t in con.execute(
        "SELECT table_schema, table_name FROM information_schema.tables WHERE table_schema IN ('raw','bronze','silver','gold') "
        "ORDER BY 1, 2").fetchall()]
    c = {t: q(f"SELECT count(*) FROM {t}") for t in tabelas}
    rep = {"contagens": c, "flags_pct": {}, "removidos": {}}
    for t in ("ssp_bo", "relatos"):
        n = c[f"bronze.{t}"]
        flags = [f for (f,) in con.execute(
            f"SELECT column_name FROM information_schema.columns WHERE table_schema='bronze' AND table_name='{t}' "
            "AND column_name LIKE 'flag_%'").fetchall()]
        rep["flags_pct"][f"bronze.{t}"] = {
            f: round(100 * q(f"SELECT count(*) FILTER (WHERE {f}) FROM bronze.{t}") / max(n, 1), 2) for f in flags}
        rep["removidos"][t] = {"dedup_bronze": c[f"raw.{t}"] - n, "descartados_silver": n - c[f"silver.{t}"]}
    rep["raw_ingest_log"] = [dict(zip(("arquivo", "aba", "linhas_lidas", "linhas_capital", "status", "motivo"), r)) for r in
                             con.execute("SELECT * FROM raw.ingest_log ORDER BY 1, 2").fetchall()]
    rep["cobertura_silver"] = dict(zip(("min", "max"), map(str, con.execute(
        "SELECT min(data_ocorrencia), max(data_ocorrencia) FROM silver.ssp_bo").fetchone())))
    rep["niveis_atencao"] = dict(con.execute(
        "SELECT nivel_atencao, count(*) FROM gold.atencao_hexagono GROUP BY 1 ORDER BY 1").fetchall())
    con.close()
    config.relatorios().mkdir(parents=True, exist_ok=True)
    (config.relatorios() / "qualidade.json").write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    print("[qualidade] contagens:", c)
    print("[qualidade] cobertura silver:", rep["cobertura_silver"])
    print("[qualidade] abas ignoradas:", [(r["arquivo"], r["aba"], r["motivo"]) for r in rep["raw_ingest_log"] if r["status"] != "ok"])
    print("[qualidade] removidos:", rep["removidos"])
    print("[qualidade] flags bronze.ssp_bo (%):", rep["flags_pct"]["bronze.ssp_bo"])
    return rep
