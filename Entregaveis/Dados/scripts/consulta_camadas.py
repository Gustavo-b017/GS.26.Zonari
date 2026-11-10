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
