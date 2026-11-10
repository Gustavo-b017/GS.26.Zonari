"""Gera amostras/ssp_amostra_<ano>.xlsx a partir dos arquivos reais da SSP-SP (seed fixa), um por ano.
Mesma estrutura de abas/colunas do ano de origem (os layouts de 2022 e 2025 diferem), SEM LOGRADOURO e NUMERO_LOGRADOURO (LGPD).
Uso: python scripts/gerar_amostra.py [SPDadosCriminais_2022.xlsx SPDadosCriminais_2025.xlsx ...]  (padrão: 2022 e 2025 em data/downloads)"""
import random
import sys
from pathlib import Path

from openpyxl import Workbook
from python_calamine import CalamineWorkbook

RAIZ = Path(__file__).resolve().parent.parent
SEED, N_CAPITAL, N_OUTROS = 2026, 750, 15  # por aba
PROIBIDAS = {"LOGRADOURO", "NUMERO_LOGRADOURO"}


def _amostrar(linhas, col_mun, rnd):
    cap, out = [], []
    for i, r in enumerate(linhas):
        (cap if str(r[col_mun]).strip() == "S.PAULO" else out).append(i)
    return set(rnd.sample(cap, N_CAPITAL)) | set(rnd.sample(out, N_OUTROS))


def main(origem: Path, destino: Path) -> None:
    rnd = random.Random(SEED)
    src = CalamineWorkbook.from_path(str(origem))
    wb = Workbook(write_only=True)
    campos = wb.create_sheet("CAMPOS_DA_TABELA_SPDADOS")
    campos.append(["Aba ignorada pelo pipeline (dicionário de campos da SSP-SP no arquivo original)."])
    for aba in src.sheet_names:
        if aba.upper().startswith("CAMPOS"):
            continue
        linhas = src.get_sheet_by_name(aba).to_python()
        cab = linhas[0]
        manter = [i for i, c in enumerate(cab) if c not in PROIBIDAS]
        corpo = linhas[1:]
        escolhidas = _amostrar(corpo, next(cab.index(c) for c in ("NOME_MUNICIPIO", "CIDADE") if c in cab), rnd)
        ws = wb.create_sheet(aba)
        ws.append([cab[i] for i in manter])
        for i in sorted(escolhidas):
            ws.append([corpo[i][j] for j in manter])
    destino.parent.mkdir(parents=True, exist_ok=True)
    wb.save(destino)
    print(f"{destino} ({destino.stat().st_size} bytes)")


if __name__ == "__main__":
    origens = [Path(a) for a in sys.argv[1:]] or [RAIZ / "data" / "downloads" / f"SPDadosCriminais_{a}.xlsx" for a in (2022, 2025)]
    for o in origens:
        main(o, RAIZ / "amostras" / f"ssp_amostra_{o.stem.rsplit('_', 1)[1]}.xlsx")
