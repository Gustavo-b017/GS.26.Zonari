"""Relatório de qualidade: perfil da raw, contagens por camada, % de cada flag e linhas removidas por etapa."""
import json

from . import config
from .silver import ULTIMA_VERSAO


_DATA = ("coalesce(try_cast(data_ocorrencia_bo AS DATE), CASE WHEN try_cast(data_ocorrencia_bo AS DOUBLE) BETWEEN 1 AND 80000 "
         "THEN DATE '1899-12-30' + CAST(floor(try_cast(data_ocorrencia_bo AS DOUBLE)) AS INTEGER) END)")  # ISO ou serial Excel
_TOP5 = ("rubrica", "natureza_apurada", "bairro", "desc_periodo")


def perfil_raw(con) -> dict:
    """Perfilamento da raw.ssp_bo (antes de limpar): nulos (NULL ou texto 'NULL') e cardinalidade por coluna, top 5 de colunas
    categóricas e menor/maior data. Uma passada SQL por coluna, sem trazer a tabela para a memória."""
    cols = [c for (c,) in con.execute("SELECT column_name FROM information_schema.columns WHERE table_schema='raw' AND "
                                      "table_name='ssp_bo' AND NOT starts_with(column_name, '_')").fetchall()]
    perfil = {"colunas": {c: dict(zip(("nulos", "cardinalidade"), con.execute(
        f"SELECT count(*) FILTER (WHERE {c} IS NULL OR upper({c}) = 'NULL'), count(DISTINCT {c}) FROM raw.ssp_bo").fetchone()))
        for c in cols}}
    perfil["top5"] = {c: [[v, k] for v, k in con.execute(
        f"SELECT {c}, count(*) FROM raw.ssp_bo GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 5").fetchall()] for c in _TOP5}
    perfil["data_ocorrencia"] = dict(zip(("min", "max"), map(str, con.execute(f"SELECT min({_DATA}), max({_DATA}) FROM raw.ssp_bo").fetchone())))
    return perfil


def gerar() -> dict:
    con = config.conectar()

    def q(s):
        return con.execute(s).fetchone()[0]

    tabelas = [f"{s}.{t}" for s, t in con.execute(
        "SELECT table_schema, table_name FROM information_schema.tables WHERE table_schema IN ('raw','bronze','silver','gold') "
        "ORDER BY 1, 2").fetchall()]
    c = {t: q(f"SELECT count(*) FROM {t}") for t in tabelas}
    rep = {"contagens": c, "perfil_raw": perfil_raw(con), "flags_pct": {}, "removidos": {}}
    for t in ("ssp_bo", "relatos"):
        n = c[f"bronze.{t}"]
        flags = [f for (f,) in con.execute(
            f"SELECT column_name FROM information_schema.columns WHERE table_schema='bronze' AND table_name='{t}' "
            "AND column_name LIKE 'flag_%'").fetchall()]
        rep["flags_pct"][f"bronze.{t}"] = {
            f: round(100 * q(f"SELECT count(*) FILTER (WHERE {f}) FROM bronze.{t}") / max(n, 1), 2) for f in flags}
        neg = q(f"SELECT count(*) FROM (SELECT {ULTIMA_VERSAO} AS rk FROM bronze.ssp_bo) WHERE rk > 1") if t == "ssp_bo" else 0
        rep["removidos"][t] = {"dedup_tecnica_bronze": c[f"raw.{t}"] - n, "dedup_negocio_silver": neg,
                               "descartados_flags_silver": n - neg - c[f"silver.{t}"]}
    rep["raw_ingest_log"] = [dict(zip(("arquivo", "aba", "linhas_lidas", "linhas_capital", "linhas_sem_localizacao", "status", "motivo"), r)) for r in
                             con.execute("SELECT * FROM raw.ingest_log ORDER BY 1, 2").fetchall()]
    rep["sem_localizacao"] = {"descartadas_raw": sum(r["linhas_sem_localizacao"] for r in rep["raw_ingest_log"]),
                              "capital": sum(r["linhas_capital"] for r in rep["raw_ingest_log"])}
    rep["cobertura_silver"] = dict(zip(("min", "max"), map(str, con.execute(
        "SELECT min(data_ocorrencia), max(data_ocorrencia) FROM silver.ssp_bo").fetchone())))
    rep["relatos_gold"] = dict(zip(("hexagonos_com_relatos_90d", "relatos_90d"), con.execute(
        "SELECT count(*) FILTER (WHERE relatos_90d > 0), coalesce(sum(relatos_90d), 0) FROM gold.atencao_hexagono").fetchone()))
    rep["niveis_atencao"] = dict(con.execute(
        "SELECT nivel_atencao, count(*) FROM gold.atencao_hexagono GROUP BY 1 ORDER BY 1").fetchall())
    con.close()
    config.relatorios().mkdir(parents=True, exist_ok=True)
    (config.relatorios() / "qualidade.json").write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    print("[qualidade] contagens:", c)
    print("[qualidade] cobertura silver:", rep["cobertura_silver"])
    print("[qualidade] abas ignoradas:", [(r["arquivo"], r["aba"], r["motivo"]) for r in rep["raw_ingest_log"] if r["status"] != "ok"])
    print("[qualidade] sem localização (descartadas na raw):", rep["sem_localizacao"])
    print("[qualidade] removidos:", rep["removidos"])
    print("[qualidade] relatos na janela de 90 dias (gold):", rep["relatos_gold"])
    print("[qualidade] perfil raw, datas:", rep["perfil_raw"]["data_ocorrencia"], "| nulos:",
          {k: v["nulos"] for k, v in rep["perfil_raw"]["colunas"].items() if v["nulos"]})
    print("[qualidade] flags bronze.ssp_bo (%):", rep["flags_pct"]["bronze.ssp_bo"])
    return rep
