"""Renderiza evidencias/consulta_camadas.txt como PNG (prints/05_consulta_camadas.png). Uso: python relatorio/consulta_png.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
linhas = (RAIZ / "evidencias" / "consulta_camadas.txt").read_text(encoding="utf-8").rstrip().split("\n")
fig = plt.figure(figsize=(9.5, 0.215 * len(linhas) + 0.5), dpi=130, facecolor="#1e1e1e")
for i, l in enumerate(linhas):
    cor = "#7fd1ff" if l.startswith("==") else "#e6e6e6"
    fig.text(0.02, 1 - (i + 1.2) / (len(linhas) + 2.2), l, family="monospace", fontsize=8.5, color=cor, va="center")
(RAIZ / "evidencias" / "prints").mkdir(exist_ok=True)
fig.savefig(RAIZ / "evidencias" / "prints" / "05_consulta_camadas.png", facecolor=fig.get_facecolor())
