"""Semente do app (exportacao/app/hexagonos.csv): colunas, score = percent_rank sobre todos e filtro de atenção."""
import csv

from zonari_dados import config

COLUNAS = ["h3", "score", "nivel_atencao", "bos_12m", "bos_furto", "bos_roubo", "bos_contra_pessoa", "bos_outros",
           "total_relatos", "bairro"]


def _csv():
    with open(config.saida() / "exportacao" / "app" / "hexagonos.csv", encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def test_colunas_sem_dado_pessoal(pipeline):
    campos, _ = _csv()
    assert campos == COLUNAS


def test_so_hexagonos_com_atencao(con, pipeline):
    _, linhas = _csv()
    esperado = con.execute("SELECT count(*) FROM gold.atencao_hexagono WHERE indice_atencao_12m > 0").fetchone()[0]
    assert len(linhas) == esperado


def test_score_percent_rank_sobre_todos_os_hexagonos(con, pipeline):
    # percent_rank = nº de hexágonos com índice menor / (N - 1), N = todos os hexágonos da gold (inclui índice 0)
    _, linhas = _csv()
    indice = dict(con.execute("SELECT h3_r9, indice_atencao_12m FROM gold.atencao_hexagono").fetchall())
    n = len(indice)
    for l in linhas:
        x = indice[l["h3"]]
        menores = sum(1 for v in indice.values() if v < x)
        assert abs(float(l["score"]) - menores / (n - 1)) <= 5e-5 + 1e-9
        assert len(l["score"].split(".")[1]) == 4


def test_nivel_coerente_e_categorias_na_janela_12m(con, pipeline):
    _, linhas = _csv()
    ref = con.execute("SELECT max(data_ocorrencia) FROM silver.ssp_bo").fetchone()[0]
    for l in linhas:
        s = float(l["score"])
        assert l["nivel_atencao"] == ("elevado" if s >= 0.9 else "moderado" if s >= 0.5 else "baixo")
        cats = dict(con.execute("SELECT categoria, count(*) FROM silver.ssp_bo WHERE h3_r9 = ? AND data_ocorrencia > ? - 365 "
                                "GROUP BY 1", [l["h3"], ref]).fetchall())
        assert cats.get("furto", 0) == int(l["bos_furto"])
        assert sum(cats.values()) == int(l["bos_12m"]) == sum(int(l[k]) for k in ("bos_furto", "bos_roubo", "bos_contra_pessoa", "bos_outros"))
