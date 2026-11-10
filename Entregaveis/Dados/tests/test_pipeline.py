import json
import re

import h3
from python_calamine import CalamineWorkbook

from tests.conftest import contagens
from zonari_dados import __main__ as cli
from zonari_dados import bronze, config, raw

ALARMISTAS = re.compile(r"perig|arriscad|violent|insegur|risco|panico|terror", re.I)


def test_filtro_capital_igualdade_exata(con):
    assert con.execute("SELECT count(*) FROM raw.ssp_bo WHERE nome_municipio <> 'S.PAULO'").fetchone()[0] == 0
    lidas, capital = con.execute("SELECT sum(linhas_lidas), sum(linhas_capital) FROM raw.ingest_log").fetchone()
    assert lidas > capital > 0  # a amostra traz linhas de outros municípios, descartadas
    assert con.execute("SELECT count(*) FROM raw.ssp_bo").fetchone()[0] == capital


def test_lgpd_sem_logradouro_em_nenhuma_camada(con):
    cols = con.execute("SELECT table_name, column_name FROM information_schema.columns "
                       "WHERE table_schema IN ('raw','bronze','silver','gold')").fetchall()
    assert not [c for c in cols if re.search(r"logradouro|numero", c[1], re.I)]
    wb = CalamineWorkbook.from_path(str(config.AMOSTRAS / "ssp_amostra.xlsx"))
    cab = wb.get_sheet_by_name("JAN-JUN_2025").to_python()[0]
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
    assert q("SELECT sum(total_bos) FROM gold.serie_mensal_hexagono") == q("SELECT count(*) FROM silver.ssp_bo")
    assert q("SELECT sum(total_relatos) FROM gold.serie_mensal_hexagono") == q("SELECT count(*) FROM silver.relatos")
    assert {n for (n,) in con.execute("SELECT DISTINCT nivel_atencao FROM gold.atencao_hexagono").fetchall()} <= {"baixo", "moderado", "elevado"}


def test_vocabulario_de_atencao_nos_relatos(con):
    assert not [t for (t,) in con.execute("SELECT texto FROM silver.relatos").fetchall() if ALARMISTAS.search(t)]


def test_bronze_serial_hora_flags_e_dedup(pipeline, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "db", lambda: tmp_path / "edge.duckdb")
    con = config.conectar()
    con.execute(raw._ddl("raw.ssp_bo", raw.COLUNAS_SSP))
    #       delegacia, mun, bo, ano, data, hora, periodo, local, bairro, lat, lon, rubrica, conduta, natureza
    def L(bo, data, hora, lat, lon):
        return ["01 DP", "S.PAULO", bo, "2025.0", data, hora, "x", "x", "SE", lat, lon, "Furto (art. 155)", "x", "FURTO - OUTROS"]
    linhas = [L("A1", "45658.0", "0.5", "-23.55", "-46.63"),   # serial Excel = 2025-01-01, 0.5 = 12:00
              L("A1", "45658.0", "0.5", "-23.55", "-46.63"),   # duplicata técnica
              L("A2", "2025-03-01", "NULL", "0.0", "0.0"),
              L("A3", "2025-03-01", "10:00:00", "NULL", "NULL"),
              L("A4", "NULL", "10:00:00", "-23.55", "-46.63"),
              L("A5", "2025-03-01", "10:00:00", "-10.0", "-46.63"),
              L("A6", "1990-01-01", "10:00:00", "-23.55", "-46.63")]
    raw._inserir(con, "raw.ssp_bo", raw.COLUNAS_SSP, linhas, "t.xlsx", 0)
    con.close()
    raw.carregar_relatos()
    bronze.transformar()
    con = config.conectar()
    b = {r[0]: r for r in con.execute(
        "SELECT bo_id, data_ocorrencia, hora_ocorrencia, flag_coord_zero, flag_coord_ausente, flag_data_ausente, "
        "flag_coord_fora_sp, flag_data_fora_intervalo, flag_hora_ausente FROM bronze.ssp_bo").fetchall()}
    assert len(b) == 6  # duplicata removida
    assert str(b["01 DP|A1|2025"][1]) == "2025-01-01" and str(b["01 DP|A1|2025"][2]) == "12:00:00"
    assert b["01 DP|A2|2025"][3] and b["01 DP|A2|2025"][8]
    assert b["01 DP|A3|2025"][4]
    assert b["01 DP|A4|2025"][5]
    assert b["01 DP|A5|2025"][6]
    assert b["01 DP|A6|2025"][7]
    con.close()


def test_bo_id_e_ano_bo_sem_ponto_zero(con):
    assert con.execute("SELECT typeof(ano_bo) FROM bronze.ssp_bo LIMIT 1").fetchone()[0] == "INTEGER"
    ruins = con.execute(r"SELECT count(*) FROM bronze.ssp_bo WHERE NOT regexp_matches(bo_id, '^[^|]+[|][^|]+[|][0-9]{4}$')").fetchone()[0]
    assert ruins == 0
    assert con.execute("SELECT count(*) FROM bronze.ssp_bo WHERE bo_id LIKE '%.0'").fetchone()[0] == 0


def test_idempotencia_duas_execucoes_mesmas_contagens(pipeline):
    antes = contagens()
    cli.main([])
    assert contagens() == antes == pipeline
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
