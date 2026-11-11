"""Exporta os hexágonos de maior atenção no formato de entrada da IA Generativa (IA.Generativa/dados/*.json).
Categorias do schema da GenAI: furto, roubo, outro (contra_pessoa e outros viram 'outro')."""
import json

from . import config

MAX_RELATOS = 5


def exportar(n: int = config.TOP_N_EXPORT) -> list[str]:
    con = config.conectar()
    topo = con.execute(
        "SELECT h3_r9, bairro_principal, bos_30d FROM gold.atencao_hexagono ORDER BY indice_atencao DESC, h3_r9 LIMIT ?",
        [n]).fetchall()
    ref = con.execute("SELECT max(data_ocorrencia) FROM silver.ssp_bo").fetchone()[0]
    config.exportacao().mkdir(parents=True, exist_ok=True)
    for f in config.exportacao().glob("hexagono_*.json"):
        f.unlink()
    saida = []
    for i, (h, bairro, bos_30d) in enumerate(topo, 1):
        cat = dict(con.execute(
            "SELECT CASE WHEN categoria IN ('furto','roubo') THEN categoria ELSE 'outro' END, count(*) FROM silver.ssp_bo "
            "WHERE h3_r9 = ? AND data_ocorrencia > ? - 30 GROUP BY 1 ORDER BY 1", [h, ref]).fetchall())
        relatos = [{"id": r[0], "texto": r[1], "confirmacoes": r[2]} for r in con.execute(
            "SELECT relato_id, texto, confirmacoes FROM silver.relatos WHERE h3_r9 = ? "
            "ORDER BY confirmacoes DESC, relato_id LIMIT ?", [h, MAX_RELATOS]).fetchall()]
        nome = (bairro or "bairro não informado").title()
        doc = {"h3_index": h, "nome_referencia": f"Região de {nome} (referência aproximada)",
               "bos": {"total_30d": bos_30d, "por_categoria": cat}, "relatos": relatos}
        p = config.exportacao() / f"hexagono_{i:02d}.json"
        p.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
        saida.append(str(p))
    con.close()
    print(f"[exportar] {len(saida)} hexágonos em {config.exportacao()}")
    return saida


def exportar_app() -> str:
    """Semente do mapa do MVP (app/backend/seed/hexagonos.csv), janela de 12 meses. score = percent_rank do
    indice_atencao_12m sobre TODOS os hexágonos (4 casas); nivel_atencao = mesma regra de corte da gold (0,9/0,5) sobre
    esse percent_rank; só indice_atencao_12m > 0. bos_12m e as categorias bos_* contam a mesma janela (ref - 365, ref]
    (a gold guarda categoria no histórico todo, por isso vêm da silver). Sem logradouro/lat/lon."""
    con = config.conectar()
    destino = config.saida() / "exportacao" / "app" / "hexagonos.csv"
    destino.parent.mkdir(parents=True, exist_ok=True)
    con.execute(f"""
        COPY (
          WITH ref AS (SELECT max(data_ocorrencia) AS d FROM silver.ssp_bo),
          c AS (
            SELECT h3_r9, count(*) FILTER (WHERE categoria = 'furto') AS bos_furto,
              count(*) FILTER (WHERE categoria = 'roubo') AS bos_roubo,
              count(*) FILTER (WHERE categoria = 'contra_pessoa') AS bos_contra_pessoa,
              count(*) FILTER (WHERE categoria = 'outros') AS bos_outros
            FROM silver.ssp_bo, ref WHERE data_ocorrencia > ref.d - 365 GROUP BY h3_r9),
          t AS (
            SELECT g.h3_r9 AS h3, percent_rank() OVER (ORDER BY g.indice_atencao_12m) AS pr, g.indice_atencao_12m,
              g.bos_12m, coalesce(c.bos_furto, 0) AS bos_furto, coalesce(c.bos_roubo, 0) AS bos_roubo,
              coalesce(c.bos_contra_pessoa, 0) AS bos_contra_pessoa, coalesce(c.bos_outros, 0) AS bos_outros,
              g.total_relatos, g.bairro_principal AS bairro
            FROM gold.atencao_hexagono g LEFT JOIN c ON c.h3_r9 = g.h3_r9)
          SELECT h3, printf('%.4f', pr) AS score,
            CASE WHEN pr >= 0.9 THEN 'elevado' WHEN pr >= 0.5 THEN 'moderado' ELSE 'baixo' END AS nivel_atencao,
            bos_12m, bos_furto, bos_roubo, bos_contra_pessoa, bos_outros, total_relatos, bairro
          FROM t WHERE indice_atencao_12m > 0 ORDER BY h3
        ) TO '{destino.as_posix()}' (HEADER, DELIMITER ',')""")
    n = con.execute(f"SELECT count(*) FROM read_csv('{destino.as_posix()}')").fetchone()[0]
    con.close()
    print(f"[exportar_app] {n} hexágonos em {destino}")
    return str(destino)
