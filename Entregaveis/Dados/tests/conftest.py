"""Tudo roda só com a amostra versionada, sem rede, em diretório temporário."""
import os
import tempfile

_TMP = tempfile.mkdtemp(prefix="zonari_testes_")
os.environ["ZONARI_DATA_DIR"] = _TMP
os.environ["ZONARI_FONTE"] = "amostra"

import duckdb  # noqa: E402
import pytest  # noqa: E402

from zonari_dados import __main__ as cli  # noqa: E402
from zonari_dados import config  # noqa: E402

TABELAS = ("raw.ssp_bo", "raw.relatos", "bronze.ssp_bo", "bronze.relatos", "silver.ssp_bo", "silver.relatos",
           "gold.atencao_hexagono", "gold.serie_mensal_hexagono", "gold.atencao_trimestral_hexagono")


def contagens() -> dict:
    con = duckdb.connect(str(config.db()), read_only=True)
    r = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in TABELAS}
    con.close()
    return r


@pytest.fixture(scope="session")
def pipeline():
    cli.main([])
    return contagens()


@pytest.fixture
def con(pipeline):
    c = duckdb.connect(str(config.db()), read_only=True)
    yield c
    c.close()
