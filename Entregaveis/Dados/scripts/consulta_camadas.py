"""Consulta DuckDB de evidência: contagens por camada, níveis de atenção e top 10 da gold (só h3 e contagens).
Uso: python scripts/consulta_camadas.py [saida.txt]  (lê data/zonari.duckdb; ZONARI_FONTE=amostra para a amostra)"""
import sys
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from zonari_dados import config  # noqa: E402


def consultar() -> str:
    con = duckdb.connect(str(config.db()), read_only=True)
    ts = con.execute("SELECT table_schema||'.'||table_name FROM information_schema.tables ORDER BY 1").fetchall()
    out = [f"duckdb {duckdb.__version__} | {config.db().relative_to(RAIZ)}", "", "== linhas por tabela =="]
    for (t,) in ts:
        out.append(f"{t:<32}{con.execute(f'SELECT count(*) FROM {t}').fetchone()[0]:>10,}".replace(",", "."))
    out += ["", "== por arquivo de origem (ano): capital, sem localizacao (descartadas na raw), raw, bronze ==",
            f"{'arquivo':<28}{'capital':>10}{'sem_loc':>10}{'raw':>10}{'bronze':>10}"]
    for a, c_, sl, r, b in con.execute("SELECT l.f, l.c, l.s, coalesce(r.n, 0), coalesce(b.n, 0) FROM (SELECT arquivo f, sum(linhas_capital) c, "
                                       "sum(linhas_sem_localizacao) s FROM raw.ingest_log GROUP BY 1) l LEFT JOIN (SELECT _source_file f, count(*) n "
                                       "FROM raw.ssp_bo GROUP BY 1) r USING (f) LEFT JOIN (SELECT _source_file f, count(*) n FROM bronze.ssp_bo "
                                       "GROUP BY 1) b USING (f) ORDER BY 1").fetchall():
        out.append(f"{a:<28}{c_:>10,}{sl:>10,}{r:>10,}{b:>10,}".replace(",", "."))
    out += ["", "== por ano da ocorrencia (data do fato) ==", f"{'ano':<8}{'bronze':>10}{'silver':>10}"]
    for a, b, v in con.execute("SELECT b.a, b.n, coalesce(s.n, 0) FROM (SELECT year(data_ocorrencia) a, count(*) n FROM bronze.ssp_bo "
                               "WHERE data_ocorrencia >= DATE '2022-01-01' GROUP BY 1) b LEFT JOIN (SELECT year(data_ocorrencia) a, count(*) n "
                               "FROM silver.ssp_bo GROUP BY 1) s USING (a) ORDER BY 1").fetchall():
        out.append(f"{a:<8}{b:>10,}{v:>10,}".replace(",", "."))
    lo, hi = con.execute("SELECT min(data_ocorrencia), max(data_ocorrencia) FROM silver.ssp_bo").fetchone()
    m0, m1, nm, nh = con.execute("SELECT min(ano_mes), max(ano_mes), count(DISTINCT ano_mes), count(DISTINCT h3_r9) FROM gold.serie_mensal_hexagono").fetchone()
    out += [f"(anos anteriores a 2022 na bronze: fatos antigos registrados depois; ficam na silver, fora da série)",
            "", f"cobertura silver.ssp_bo: {lo} a {hi}", f"gold.serie_mensal_hexagono: {nh} hexagonos x {nm} meses ({m0} a {m1})",
            "", "== gold.atencao_trimestral_hexagono: hexagonos por nivel nos 4 ultimos trimestres =="]
    for t, n_, e, m, b in con.execute("SELECT trimestre, count(*), count(*) FILTER (WHERE nivel_atencao='elevado'), count(*) FILTER (WHERE nivel_atencao='moderado'), "
                                      "count(*) FILTER (WHERE nivel_atencao='baixo') FROM gold.atencao_trimestral_hexagono GROUP BY 1 ORDER BY 1 DESC LIMIT 4").fetchall():
        out.append(f"{t}  elevado {e:>5}  moderado {m:>5}  baixo {b:>5}")
    out += ["", "== gold.atencao_hexagono por nivel_atencao =="]
    for n, c in con.execute("SELECT nivel_atencao, count(*) FROM gold.atencao_hexagono GROUP BY 1 ORDER BY 2 DESC").fetchall():
        out.append(f"{n:<12}{c:>8}")
    out += ["", "== top 10 gold.atencao_hexagono (por indice_atencao) ==",
            f"{'h3_r9':<17}{'total_bos':>10}{'bos_90d':>9}{'bos_30d':>9}{'relatos_90d':>12}{'indice':>8}  nivel"]
    for r in con.execute("SELECT h3_r9,total_bos,bos_90d,bos_30d,relatos_90d,indice_atencao,nivel_atencao FROM gold.atencao_hexagono "
                         "ORDER BY indice_atencao DESC, h3_r9 LIMIT 10").fetchall():
        out.append(f"{r[0]:<17}{r[1]:>10}{r[2]:>9}{r[3]:>9}{r[4]:>12}{r[5]:>8}  {r[6]}")
    return "\n".join(out)


if __name__ == "__main__":
    txt = consultar()
    print(txt)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(txt + "\n", encoding="utf-8")
