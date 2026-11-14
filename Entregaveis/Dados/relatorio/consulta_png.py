"""Renderiza textos de evidencia como PNG em proporção de celular (largura ~830 px): consulta_camadas.txt -> prints/05_consulta_camadas.png
e log_raw_ssp.txt (log real da task raw_ssp, copiado do Airflow) -> prints/04_log_raw_ssp.png. Uso: python relatorio/consulta_png.py"""
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
EV = RAIZ / "evidencias"


def renderizar(txt: Path, png: str, fonte: float, largura: int):
    linhas = []
    for l in txt.read_text(encoding="utf-8").rstrip().split("\n"):
        linhas += textwrap.wrap(l, largura, subsequent_indent="  ") or [""]
    fig = plt.figure(figsize=(4.4, fonte * 1.75 / 72 * len(linhas) + 0.4), dpi=190, facecolor="#1e1e1e")
    for i, l in enumerate(linhas):
        cor = "#7fd1ff" if l.startswith("==") else "#e6e6e6"
        fig.text(0.03, 1 - (i + 1.2) / (len(linhas) + 2.2), l, family="monospace", fontsize=fonte, color=cor, va="center")
    (EV / "prints").mkdir(exist_ok=True)
    fig.savefig(EV / "prints" / png, facecolor=fig.get_facecolor())


renderizar(EV / "consulta_camadas.txt", "05_consulta_camadas.png", 5.2, 86)
renderizar(EV / "log_raw_ssp.txt", "04_log_raw_ssp.png", 5.6, 66)
