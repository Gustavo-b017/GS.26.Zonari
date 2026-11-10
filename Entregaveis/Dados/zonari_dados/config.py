"""Configuração por variáveis de ambiente (sem segredos: as fontes são públicas)."""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DADOS = Path(os.environ.get("ZONARI_DATA_DIR", RAIZ / "data"))
AMOSTRAS = Path(os.environ.get("ZONARI_AMOSTRAS_DIR", RAIZ / "amostras"))
DOWNLOADS = DADOS / "downloads"

INDICE_SSP = "https://www.ssp.sp.gov.br/assets/estatistica/transparencia/spDados160_516.json"
HOST_SSP = "https://www.ssp.sp.gov.br/"
MUNICIPIO = "S.PAULO"  # igualdade exata: existe 'PAULO DE FARIA'
H3_RES = 9
TOP_N_EXPORT = 10


def fonte() -> str:
    f = os.environ.get("ZONARI_FONTE", "ssp").lower()
    if f not in ("ssp", "amostra"):
        raise ValueError("ZONARI_FONTE deve ser 'ssp' ou 'amostra'")
    return f


def anos() -> list[int] | None:
    """None = todos os anos do índice da SSP (padrão); senão a lista de ZONARI_SSP_ANOS (ex.: '2024,2025')."""
    v = os.environ.get("ZONARI_SSP_ANOS", "todos").strip().lower()
    return None if v in ("", "todos") else [int(a) for a in v.split(",") if a.strip()]


def saida() -> Path:
    """Dados do SSP real ficam em data/; a amostra em data/amostra/ (não sobrescreve o resultado real)."""
    return DADOS if fonte() == "ssp" else DADOS / "amostra"


def db() -> Path:
    return saida() / "zonari.duckdb"


def relatorios() -> Path:
    return saida() / "relatorios"


def exportacao() -> Path:
    return saida() / "exportacao" / "genai"


def recriar_db() -> None:
    """Apaga o banco (e o .wal) do run; chamada só pela raw_ssp, a 1ª task que escreve (raw_relatos, bronze... só recriam suas tabelas)."""
    for p in (db(), db().with_name(db().name + ".wal")):
        p.unlink(missing_ok=True)


def conectar():
    import duckdb
    saida().mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db()))
    for s in ("raw", "bronze", "silver", "gold"):
        con.execute(f"CREATE SCHEMA IF NOT EXISTS {s}")
    return con
