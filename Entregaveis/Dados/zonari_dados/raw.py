"""Camada raw: dado como veio, tudo VARCHAR + linhagem. LGPD: LOGRADOURO/NUMERO_LOGRADOURO nunca são lidos."""
import csv
from datetime import date, datetime, time
from pathlib import Path

import pandas as pd
from python_calamine import CalamineWorkbook

from . import config

# colunas da SSP que entram (cabeçalho ASCII; as *_CIRCUNSCRIÇÃO com mojibake e o endereço ficam de fora)
COLUNAS_SSP = ["NOME_DELEGACIA", "NOME_MUNICIPIO", "NUM_BO", "ANO_BO", "DATA_OCORRENCIA_BO", "HORA_OCORRENCIA_BO", "DESC_PERIODO",
               "DESCR_TIPOLOCAL", "BAIRRO", "LATITUDE", "LONGITUDE", "RUBRICA", "DESCR_CONDUTA", "NATUREZA_APURADA"]
# harmonização entre anos: nome canônico -> nomes possíveis no cabeçalho (ordem = preferência); o resto é igual em todos os anos
ALIAS = {"NOME_MUNICIPIO": ["NOME_MUNICIPIO", "CIDADE"], "DESC_PERIODO": ["DESC_PERIODO", "DESCR_PERIODO"],
         "DESCR_TIPOLOCAL": ["DESCR_TIPOLOCAL", "DESCR_SUBTIPOLOCAL"]}
OPCIONAIS = {"DESC_PERIODO", "DESCR_TIPOLOCAL", "DESCR_CONDUTA"}  # ausentes viram NULL; não alimentam silver/gold
COLUNAS_RELATOS = ["relato_id", "bairro", "latitude", "longitude", "categoria", "data", "texto", "confirmacoes"]
LOTE = 50_000


def _s(v) -> str | None:
    """Célula -> texto. Tira espaços nas pontas: o arquivo de 2022 traz valores preenchidos até a largura da coluna ('S.PAULO      ')."""
    if v is None:
        return None
    if isinstance(v, (date, datetime, time)):
        return v.isoformat()
    return str(v).strip() or None


def _ddl(tabela: str, colunas: list[str]) -> None:
    cols = ", ".join(f"{c.lower()} VARCHAR" for c in colunas)
    return f"CREATE OR REPLACE TABLE {tabela} ({cols}, _source_file VARCHAR, _ingested_at TIMESTAMP, _row_id BIGINT)"


def _inserir(con, tabela: str, colunas: list[str], linhas: list[list], arquivo: str, inicio: int) -> None:
    df = pd.DataFrame(linhas, columns=[c.lower() for c in colunas], dtype=object)
    df["_source_file"] = arquivo
    df["_ingested_at"] = datetime.now()
    df["_row_id"] = range(inicio, inicio + len(df))
    con.register("lote", df)
    con.execute(f"INSERT INTO {tabela} SELECT * FROM lote")
    con.unregister("lote")


def mapear_colunas(cab: list[str]) -> tuple[list[int | None], list[str]]:
    """Posição de cada COLUNAS_SSP no cabeçalho (None = ausente) e as essenciais que faltam."""
    idx = [next((cab.index(n) for n in ALIAS.get(c, [c]) if n in cab), None) for c in COLUNAS_SSP]
    return idx, [c for c, i in zip(COLUNAS_SSP, idx) if i is None and c not in OPCIONAIS]


def carregar_ssp(arquivos: list[Path]) -> dict:
    """Lê cada aba (uma por vez, o pico de RAM não cresce com o nº de anos), harmoniza as colunas pelo mapeamento
    ALIAS e anexa só a capital em raw.ssp_bo. Aba sem coluna essencial é ignorada, com motivo em raw.ingest_log e no log."""
    con = config.conectar()
    con.execute(_ddl("raw.ssp_bo", COLUNAS_SSP))
    con.execute("CREATE OR REPLACE TABLE raw.ingest_log (arquivo VARCHAR, aba VARCHAR, linhas_lidas BIGINT, linhas_capital BIGINT, "
                "status VARCHAR, motivo VARCHAR)")
    total = 0
    for arq in arquivos:
        wb = CalamineWorkbook.from_path(str(arq))
        for aba in wb.sheet_names:
            if aba.upper().startswith("CAMPOS"):  # dicionário de campos ("CAMPOS_..." ou "Campos da Tabela_..." em 2026)
                continue
            it = wb.get_sheet_by_name(aba).iter_rows()
            idx, falta = mapear_colunas([str(c) for c in next(it)])
            if falta:
                motivo = f"colunas essenciais ausentes: {falta}"
                print(f"[raw] ERRO {arq.name}/{aba} IGNORADA: {motivo}")
                con.execute("INSERT INTO raw.ingest_log VALUES (?,?,0,0,'ignorada',?)", [arq.name, aba, motivo])
                continue
            i_mun = idx[COLUNAS_SSP.index("NOME_MUNICIPIO")]
            lidas, cap, buf = 0, 0, []
            for row in it:
                lidas += 1
                if _s(row[i_mun]) != config.MUNICIPIO:
                    continue
                cap += 1
                buf.append([None if i is None else _s(row[i]) for i in idx])
                if len(buf) >= LOTE:
                    _inserir(con, "raw.ssp_bo", COLUNAS_SSP, buf, arq.name, total)
                    total, buf = total + len(buf), []
            if buf:
                _inserir(con, "raw.ssp_bo", COLUNAS_SSP, buf, arq.name, total)
                total += len(buf)
            con.execute("INSERT INTO raw.ingest_log VALUES (?,?,?,?,'ok',NULL)", [arq.name, aba, lidas, cap])
            print(f"[raw] {arq.name}/{aba}: {lidas} lidas, {cap} da capital")
    n = con.execute("SELECT count(*) FROM raw.ssp_bo").fetchone()[0]
    con.close()
    if n == 0:
        raise RuntimeError("raw.ssp_bo vazia: nenhuma aba com layout compatível (ver raw.ingest_log)")
    return {"raw.ssp_bo": n}


def carregar_relatos(csv_path: Path | None = None) -> dict:
    csv_path = csv_path or config.AMOSTRAS / "relatos_ficticios.csv"
    with open(csv_path, encoding="utf-8", newline="") as f:
        linhas = [[r[c] or None for c in COLUNAS_RELATOS] for r in csv.DictReader(f)]
    con = config.conectar()
    con.execute(_ddl("raw.relatos", COLUNAS_RELATOS))
    _inserir(con, "raw.relatos", COLUNAS_RELATOS, linhas, csv_path.name, 0)
    con.close()
    return {"raw.relatos": len(linhas)}
