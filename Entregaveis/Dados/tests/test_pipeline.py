import json
import re

import h3
import pytest
from python_calamine import CalamineWorkbook

from tests.conftest import contagens
from zonari_dados import __main__ as cli
from zonari_dados import bronze, config, qualidade, raw, silver

ALARMISTAS = re.compile(r"perig|arriscad|violent|insegur|risco|panico|terror", re.I)


def test_filtro_capital_igualdade_exata(con):
    assert con.execute("SELECT count(*) FROM raw.ssp_bo WHERE nome_municipio <> 'S.PAULO'").fetchone()[0] == 0
    lidas, capital = con.execute("SELECT sum(linhas_lidas), sum(linhas_capital) FROM raw.ingest_log").fetchone()
    assert lidas > capital > 0  # a amostra traz linhas de outros municípios, descartadas
    sem = con.execute("SELECT sum(linhas_sem_localizacao) FROM raw.ingest_log").fetchone()[0]
    assert con.execute("SELECT count(*) FROM raw.ssp_bo").fetchone()[0] == capital - sem


def test_sem_localizacao_descartado_na_raw_e_contado_no_log(con):
    """A amostra traz BOs sem coordenada utilizável: não chegam a nenhuma tabela, só ao raw.ingest_log."""
    sem = con.execute("SELECT sum(linhas_sem_localizacao) FROM raw.ingest_log").fetchone()[0]
    assert sem > 0
    assert con.execute("SELECT count(*) FROM raw.ssp_bo WHERE NOT (try_cast(latitude AS DOUBLE) BETWEEN -24.1 AND -23.3 "
                       "AND try_cast(longitude AS DOUBLE) BETWEEN -46.9 AND -46.3)").fetchone()[0] == 0
    assert con.execute("SELECT count(*) FROM bronze.ssp_bo WHERE latitude IS NULL OR longitude IS NULL").fetchone()[0] == 0
    cols = {c for (c,) in con.execute("SELECT column_name FROM information_schema.columns WHERE table_schema IN ('bronze','silver') "
                                      "AND table_name = 'ssp_bo'").fetchall()}
    assert not {c for c in cols if c.startswith("flag_coord")}


def test_localizado_regra_unica():
    ok = ("-23.55", "-46.63")
    assert raw.localizado(*ok)
    for ruim in [(None, "-46.63"), ("NULL", "-46.63"), ("-23.55", None), ("0", "0"), ("0.0", "-46.63"), ("abc", "-46.63"),
                 ("nan", "-46.63"), ("-10.0", "-46.63"), ("-23.55", "-40.0"), ("-23,55", "-46,63")]:
        assert not raw.localizado(*ruim), ruim


def test_lgpd_sem_logradouro_em_nenhuma_camada(con):
    cols = con.execute("SELECT table_name, column_name FROM information_schema.columns "
                       "WHERE table_schema IN ('raw','bronze','silver','gold')").fetchall()
    assert not [c for c in cols if re.search(r"logradouro|numero", c[1], re.I)]
    for arq in config.AMOSTRAS.glob("ssp_amostra_*.xlsx"):
        wb = CalamineWorkbook.from_path(str(arq))
        for aba in wb.sheet_names[1:]:
            cab = wb.get_sheet_by_name(aba).to_python()[0]
            assert "LOGRADOURO" not in cab and "NUMERO_LOGRADOURO" not in cab


def test_lat_lon_somente_na_bronze(con):
    for t in ("silver.ssp_bo", "silver.relatos", "gold.atencao_hexagono", "gold.serie_mensal_hexagono"):
        cols = [c for (c,) in con.execute(f"SELECT column_name FROM information_schema.columns WHERE table_schema||'.'||table_name='{t}'").fetchall()]
        assert not {"latitude", "longitude", "lat", "lon"} & set(cols), t


def test_h3_res9_valido(con):
    for t in ("silver.ssp_bo", "silver.relatos", "gold.atencao_hexagono"):
        for (h,) in con.execute(f"SELECT DISTINCT h3_r9 FROM {t}").fetchall():
            assert h3.is_valid_cell(h) and h3.get_resolution(h) == 9


def test_gold_coerente_com_silver(con):
    q = lambda s: con.execute(s).fetchone()[0]
    assert q("SELECT sum(total_bos) FROM gold.atencao_hexagono") == q("SELECT count(*) FROM silver.ssp_bo")
    assert q("SELECT sum(total_relatos) FROM gold.atencao_hexagono") == q("SELECT count(*) FROM silver.relatos")
    assert q("SELECT sum(bos_furto+bos_roubo+bos_contra_pessoa+bos_outros) FROM gold.atencao_hexagono") == q("SELECT count(*) FROM silver.ssp_bo")
    assert q("SELECT sum(total_bos) FROM gold.serie_mensal_hexagono") == q("SELECT count(*) FROM silver.ssp_bo WHERE data_ocorrencia >= '2022-01-01'")
    assert q("SELECT sum(total_relatos) FROM gold.serie_mensal_hexagono") == q("SELECT count(*) FROM silver.relatos WHERE ano_mes BETWEEN '2022-01' AND (SELECT strftime(max(data_ocorrencia), '%Y-%m') FROM silver.ssp_bo)")
    assert {n for (n,) in con.execute("SELECT DISTINCT nivel_atencao FROM gold.atencao_hexagono").fetchall()} <= {"baixo", "moderado", "elevado"}


def test_vocabulario_de_atencao_nos_relatos(con):
    assert not [t for (t,) in con.execute("SELECT texto FROM silver.relatos").fetchall() if ALARMISTAS.search(t)]


def test_bronze_serial_hora_flags_e_dedup(pipeline, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "db", lambda: tmp_path / "edge.duckdb")
    con = config.conectar()
    con.execute(raw._ddl("raw.ssp_bo", raw.COLUNAS_SSP))
    #       delegacia, mun, bo, ano, data, hora, periodo, bairro, lat, lon, rubrica, natureza
    def L(bo, data, hora, lat, lon):
        return ["01 DP", "S.PAULO", bo, "2025.0", data, hora, "x", "SE", lat, lon, "Furto (art. 155)", "FURTO - OUTROS"]
    linhas = [L("A1", "45658.0", "0.5", "-23.55", "-46.63"),   # serial Excel = 2025-01-01, 0.5 = 12:00
              L("A1", "45658.0", "0.5", "-23.55", "-46.63"),   # duplicata técnica
              L("A2", "2025-03-01", "NULL", "-23.55", "-46.63"),
              L("A4", "NULL", "10:00:00", "-23.55", "-46.63"),
              L("A6", "1990-01-01", "10:00:00", "-23.55", "-46.63"),
              L("A7", "2026-03-01", "10:00:00", "-23.55", "-46.63")]  # fato depois do fim do ano do arquivo (2025)
    raw._inserir(con, "raw.ssp_bo", raw.COLUNAS_SSP, linhas, "SPDadosCriminais_2025.xlsx", 0)
    con.close()
    raw.carregar_relatos()
    bronze.transformar()
    con = config.conectar()
    b = {r[0]: r for r in con.execute(
        "SELECT bo_id, data_ocorrencia, hora_ocorrencia, flag_data_ausente, flag_data_fora_intervalo, flag_hora_ausente "
        "FROM bronze.ssp_bo").fetchall()}
    assert len(b) == 5  # duplicata removida
    assert str(b["01 DP|A1|2025"][1]) == "2025-01-01" and str(b["01 DP|A1|2025"][2]) == "12:00:00"
    assert b["01 DP|A2|2025"][5]
    assert b["01 DP|A4|2025"][3]
    assert b["01 DP|A6|2025"][4]
    assert b["01 DP|A7|2025"][4]  # regra determinística: não depende de current_date
    con.close()


def test_bo_id_e_ano_bo_sem_ponto_zero(con):
    assert con.execute("SELECT typeof(ano_bo) FROM bronze.ssp_bo LIMIT 1").fetchone()[0] == "INTEGER"
    ruins = con.execute(r"SELECT count(*) FROM bronze.ssp_bo WHERE NOT regexp_matches(bo_id, '^[^|]+[|][^|]+[|][0-9]{4}$')").fetchone()[0]
    assert ruins == 0
    assert con.execute("SELECT count(*) FROM bronze.ssp_bo WHERE bo_id LIKE '%.0'").fetchone()[0] == 0


def test_idempotencia_duas_execucoes_mesmas_contagens(pipeline):
    antes, tam = contagens(), config.db().stat().st_size
    cli.main([])
    assert contagens() == antes == pipeline
    assert config.db().stat().st_size <= tam * 1.05  # banco recriado a cada run: o arquivo não cresce
    assert all(v > 0 for v in antes.values())


def test_exportacao_no_schema_da_genai(pipeline):
    arquivos = sorted(config.exportacao().glob("hexagono_*.json"))
    assert 0 < len(arquivos) <= config.TOP_N_EXPORT
    for a in arquivos:
        d = json.loads(a.read_text(encoding="utf-8"))
        assert set(d) == {"h3_index", "nome_referencia", "bos", "relatos"}
        assert h3.is_valid_cell(d["h3_index"])
        assert set(d["bos"]) == {"total_30d", "por_categoria"} and isinstance(d["bos"]["total_30d"], int)
        assert set(d["bos"]["por_categoria"]) <= {"furto", "roubo", "outro"}
        assert sum(d["bos"]["por_categoria"].values()) == d["bos"]["total_30d"]
        for r in d["relatos"]:
            assert set(r) == {"id", "texto", "confirmacoes"} and isinstance(r["confirmacoes"], int)
        assert not ALARMISTAS.search(d["nome_referencia"])


# ---- multi-ano: harmonização, dedup entre anos, série da linha do tempo ----

def test_harmonizacao_dois_layouts_na_raw(con):
    """2022 (CIDADE, DESCR_PERIODO, valores com espaços à direita) e 2025 (NOME_MUNICIPIO) caem nas mesmas colunas."""
    por_arq = dict(con.execute("SELECT _source_file, count(*) FROM raw.ssp_bo GROUP BY 1").fetchall())
    assert set(por_arq) == {"ssp_amostra_2022.xlsx", "ssp_amostra_2025.xlsx"} and all(v > 0 for v in por_arq.values())
    assert con.execute("SELECT count(*) FROM raw.ingest_log WHERE status <> 'ok'").fetchone()[0] == 0
    for arq in por_arq:  # colunas essenciais preenchidas em cada layout
        nulos = con.execute("SELECT count(*) FILTER (WHERE nome_municipio IS NULL OR num_bo IS NULL OR rubrica IS NULL OR "
                            "natureza_apurada IS NULL OR data_ocorrencia_bo IS NULL OR nome_delegacia IS NULL) FROM raw.ssp_bo "
                            "WHERE _source_file = ?", [arq]).fetchone()[0]
        assert nulos == 0, arq
    assert con.execute("SELECT count(*) FROM raw.ssp_bo WHERE nome_delegacia <> trim(nome_delegacia) OR bairro <> trim(bairro)").fetchone()[0] == 0
    assert {a for (a,) in con.execute("SELECT DISTINCT ano_bo FROM bronze.ssp_bo").fetchall()} >= {2022, 2025}


def test_layout_incompativel_vira_ignorada_com_motivo(tmp_path, monkeypatch):
    from openpyxl import Workbook
    monkeypatch.setattr(config, "db", lambda: tmp_path / "x.duckdb")
    cab = [c for c in raw.COLUNAS_SSP if c != "LATITUDE"]  # sem LATITUDE: essencial
    wb = Workbook()
    ws = wb.active
    ws.title = "JAN-JUN_2021"
    ws.append(cab)
    ws.append(["x"] * len(cab))
    wb.save(tmp_path / "SPDadosCriminais_2021.xlsx")
    idx, falta = raw.mapear_colunas(cab)
    assert falta == ["LATITUDE"] and idx[raw.COLUNAS_SSP.index("LATITUDE")] is None
    with pytest.raises(RuntimeError):  # nada compatível -> falha clara, nunca silenciosa
        raw.carregar_ssp([tmp_path / "SPDadosCriminais_2021.xlsx"])
    con = config.conectar()
    arq, aba, st, motivo = con.execute("SELECT arquivo, aba, status, motivo FROM raw.ingest_log").fetchone()
    assert (st, aba) == ("ignorada", "JAN-JUN_2021") and "LATITUDE" in motivo
    con.close()


def test_dedup_tecnica_na_bronze_e_de_negocio_na_silver(pipeline, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "db", lambda: tmp_path / "dd.duckdb")
    con = config.conectar()
    con.execute(raw._ddl("raw.ssp_bo", raw.COLUNAS_SSP))

    def L(bo, nat, lat="-23.55", ano="2025"):
        return ["01 DP", "S.PAULO", bo, ano, "2025-12-30", "10:00:00", "x", "SE", lat, "-46.63", "Furto (art. 155)", nat]
    raw._inserir(con, "raw.ssp_bo", raw.COLUNAS_SSP, [L("B1", "FURTO - OUTROS"), L("B2", "FURTO - OUTROS"), L("B3", "FURTO - OUTROS"),
                                                      L("B3", "FURTO - OUTROS", lat="-23.56")], "SPDadosCriminais_2025.xlsx", 0)
    raw._inserir(con, "raw.ssp_bo", raw.COLUNAS_SSP, [L("B1", "FURTO - OUTROS"),               # igual: duplicata técnica entre anos
                                                      L("B2", "FURTO - OUTROS", lat="-23.50"),  # versão atualizada do mesmo BO
                                                      L("B2", "FURTO DE VEICULO")], "SPDadosCriminais_2026.xlsx", 100)  # outra natureza
    con.close()
    raw.carregar_relatos()
    bronze.transformar()
    con = config.conectar()
    r = con.execute("SELECT num_bo, natureza_apurada, latitude, _source_file FROM bronze.ssp_bo ORDER BY 1, 2, 3").fetchall()
    # bronze: só a dedup técnica (linha idêntica); a versão antiga de B2 ainda está lá
    assert [(a, b, c, d[-9:-5]) for a, b, c, d in r] == [
        ("B1", "FURTO - OUTROS", -23.55, "2026"), ("B2", "FURTO - OUTROS", -23.55, "2025"), ("B2", "FURTO - OUTROS", -23.50, "2026"),
        ("B2", "FURTO DE VEICULO", -23.55, "2026"), ("B3", "FURTO - OUTROS", -23.56, "2025"), ("B3", "FURTO - OUTROS", -23.55, "2025")]
    con.close()
    silver.transformar()
    con = config.conectar()
    por_bo = dict(con.execute("SELECT split_part(bo_id, '|', 2), count(*) FROM silver.ssp_bo GROUP BY 1").fetchall())
    assert qualidade.perfil_raw(con)["colunas"]["num_bo"]["cardinalidade"] == 3
    con.close()
    # silver: dedup de negócio, só o arquivo mais recente por chave; repetição dentro de UM arquivo permanece (B3)
    assert por_bo == {"B1": 1, "B2": 2, "B3": 2}


def test_relatos_cruzam_com_a_gold(con):
    """Guarda contra o bug em que os relatos ficavam fora da janela de 90 dias e relatos_90d era sempre 0."""
    q = lambda s: con.execute(s).fetchone()[0]
    assert q("SELECT count(*) FROM gold.atencao_hexagono WHERE relatos_90d > 0") > 0
    assert q("SELECT count(*) FROM gold.atencao_hexagono WHERE relatos_90d > 0 AND indice_atencao >= relatos_90d") > 0
    assert q("SELECT sum(relatos_90d) FROM gold.atencao_hexagono") <= q("SELECT count(*) FROM silver.relatos")


def test_perfil_raw_no_relatorio_de_qualidade(pipeline):
    rep = json.loads((config.relatorios() / "qualidade.json").read_text(encoding="utf-8"))
    p = rep["perfil_raw"]
    assert {"nome_delegacia", "rubrica", "latitude"} <= set(p["colunas"]) and "_row_id" not in p["colunas"]
    assert set(p["top5"]) == {"rubrica", "natureza_apurada", "bairro", "desc_periodo"} and all(len(v) <= 5 for v in p["top5"].values())
    assert p["data_ocorrencia"]["min"] < p["data_ocorrencia"]["max"]
    assert rep["relatos_gold"]["hexagonos_com_relatos_90d"] > 0
    rm = rep["removidos"]["ssp_bo"]
    assert rep["contagens"]["raw.ssp_bo"] - rm["dedup_tecnica_bronze"] - rm["dedup_negocio_silver"] - rm["descartados_flags_silver"]         == rep["contagens"]["silver.ssp_bo"]


def test_serie_mensal_sem_buracos_e_coerente_com_a_silver(con):
    q = lambda s: con.execute(s).fetchone()[0]
    meses = [m for (m,) in con.execute("SELECT DISTINCT ano_mes FROM gold.serie_mensal_hexagono ORDER BY 1").fetchall()]
    assert meses[0] == "2022-01" and meses[-1] == q("SELECT strftime(max(data_ocorrencia), '%Y-%m') FROM silver.ssp_bo")
    esperado = []  # todos os meses entre o primeiro e o último, sem pular nenhum
    a, m = 2022, 1
    while f"{a}-{m:02d}" <= meses[-1]:
        esperado.append(f"{a}-{m:02d}")
        a, m = (a + 1, 1) if m == 12 else (a, m + 1)
    assert meses == esperado
    hexs = q("SELECT count(DISTINCT h3_r9) FROM gold.serie_mensal_hexagono")
    assert q("SELECT count(*) FROM gold.serie_mensal_hexagono") == hexs * len(meses)  # grade densa
    assert hexs == q("SELECT count(*) FROM gold.atencao_hexagono")
    assert q("SELECT count(*) FROM gold.serie_mensal_hexagono WHERE total_bos <> bos_furto+bos_roubo+bos_contra_pessoa+bos_outros") == 0
    assert q("SELECT count(*) FROM gold.serie_mensal_hexagono WHERE total_bos = 0") > 0  # meses sem ocorrência = 0
    # por mês, bate com a silver
    dif = q("""SELECT count(*) FROM (SELECT ano_mes, sum(total_bos) a FROM gold.serie_mensal_hexagono GROUP BY 1) g
               FULL JOIN (SELECT ano_mes, count(*) b FROM silver.ssp_bo GROUP BY 1) s USING (ano_mes)
               WHERE s.ano_mes >= '2022-01' AND coalesce(a, 0) <> coalesce(b, 0)""")
    assert dif == 0
    # média móvel e variação anual recalculadas à mão em um hexágono
    h = q("SELECT h3_r9 FROM gold.serie_mensal_hexagono GROUP BY 1 ORDER BY sum(total_bos) DESC LIMIT 1")
    s = con.execute("SELECT ano_mes, total_bos, media_movel_3m, bos_ano_anterior, var_ano_anterior_pct FROM gold.serie_mensal_hexagono "
                    "WHERE h3_r9 = ? ORDER BY 1", [h]).fetchall()
    for i, (am, t, mm, ant, var) in enumerate(s):
        jan = [x[1] for x in s[max(0, i - 2):i + 1]]
        assert mm == pytest.approx(sum(jan) / len(jan), abs=0.01)
        assert (ant is None) == (i < 12) and (ant is None or ant == s[i - 12][1])
        assert var is None if not ant else var == pytest.approx(100 * (t - ant) / ant, abs=0.1)


def test_atencao_trimestral_coerente_com_a_serie(con):
    q = lambda s: con.execute(s).fetchone()[0]
    assert {n for (n,) in con.execute("SELECT DISTINCT nivel_atencao FROM gold.atencao_trimestral_hexagono").fetchall()} <= {"baixo", "moderado", "elevado"}
    assert q("SELECT sum(indice_atencao) FROM gold.atencao_trimestral_hexagono") == q("SELECT sum(total_bos) FROM gold.serie_mensal_hexagono")
    assert q("SELECT count(*) FROM gold.atencao_trimestral_hexagono WHERE indice_atencao = 0 AND nivel_atencao <> 'baixo'") == 0
    trimestres = q("SELECT count(DISTINCT trimestre) FROM gold.atencao_trimestral_hexagono")
    assert q("SELECT count(*) FROM gold.atencao_trimestral_hexagono") == trimestres * q("SELECT count(*) FROM gold.atencao_hexagono")
