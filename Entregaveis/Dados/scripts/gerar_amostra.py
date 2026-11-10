"""Gera amostras/ssp_amostra.xlsx a partir do arquivo real da SSP-SP (seed fixa).
Mesma estrutura de abas/colunas, SEM LOGRADOURO e NUMERO_LOGRADOURO (LGPD).
Uso: python scripts/gerar_amostra.py [caminho/SPDadosCriminais_2025.xlsx]"""
import random
import sys
from pathlib import Path

from openpyxl import Workbook
from python_calamine import CalamineWorkbook

RAIZ = Path(__file__).resolve().parent.parent
SEED, N_CAPITAL, N_OUTROS = 2026, 1500, 25  # por aba
PROIBIDAS = {"LOGRADOURO", "NUMERO_LOGRADOURO"}


def _amostrar(linhas, col_mun, rnd):
    cap, out = [], []
    for i, r in enumerate(linhas):
        (cap if r[col_mun] == "S.PAULO" else out).append(i)
    return set(rnd.sample(cap, N_CAPITAL)) | set(rnd.sample(out, N_OUTROS))


def main(origem: Path, destino: Path) -> None:
    rnd = random.Random(SEED)
    src = CalamineWorkbook.from_path(str(origem))
    wb = Workbook(write_only=True)
    campos = wb.create_sheet("CAMPOS_DA_TABELA_SPDADOS")
    campos.append(["Aba ignorada pelo pipeline (dicionário de campos da SSP-SP no arquivo original)."])
    for aba in src.sheet_names:
        if aba.startswith("CAMPOS"):
            continue
        linhas = src.get_sheet_by_name(aba).to_python()
        cab = linhas[0]
        manter = [i for i, c in enumerate(cab) if c not in PROIBIDAS]
        corpo = linhas[1:]
        escolhidas = _amostrar(corpo, cab.index("NOME_MUNICIPIO"), rnd)
        ws = wb.create_sheet(aba)
        ws.append([cab[i] for i in manter])
        for i in sorted(escolhidas):
            ws.append([corpo[i][j] for j in manter])
    destino.parent.mkdir(parents=True, exist_ok=True)
    wb.save(destino)
    print(f"{destino} ({destino.stat().st_size} bytes)")


if __name__ == "__main__":
    origem = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "data" / "downloads" / "SPDadosCriminais_2025.xlsx"
    main(origem, RAIZ / "amostras" / "ssp_amostra.xlsx")
