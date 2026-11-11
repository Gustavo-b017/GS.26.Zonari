"""Semente do app (exportacao/app/hexagonos.csv): colunas, score = percent_rank sobre todos e filtro de atenção."""
import csv

from zonari_dados import config

COLUNAS = ["h3", "score", "nivel_atencao", "bos_90d", "bos_furto", "bos_roubo", "bos_contra_pessoa", "bos_outros",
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
    esperado = con.execute("SELECT count(*) FROM gold.atencao_hexagono WHERE indice_atencao > 0").fetchone()[0]
    assert len(linhas) == esperado


def test_score_percent_rank_sobre_todos_os_hexagonos(con, pipeline):
    # percent_rank = nº de hexágonos com índice menor / (N - 1), N = todos os hexágonos da gold (inclui índice 0)
    _, linhas = _csv()
    indice = dict(con.execute("SELECT h3_r9, indice_atencao FROM gold.atencao_hexagono").fetchall())
    n = len(indice)
    for l in linhas:
        x = indice[l["h3"]]
        menores = sum(1 for v in indice.values() if v < x)
        assert abs(float(l["score"]) - menores / (n - 1)) <= 5e-5 + 1e-9
        assert len(l["score"].split(".")[1]) == 4
