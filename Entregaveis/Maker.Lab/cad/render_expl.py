"""Explodida: DUAS vistas lado a lado (unidade superior e unidade de leitura), pecas numeradas."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import montagem
from proj import Cam, INK, desenhar

BIAS = {"tela_gravacao": 3.0, "placa_gravacao": 3.0}
TITULOS = {"sup": "UNIDADE SUPERIOR (acima do topo do totem)", "leit": "UNIDADE DE LEITURA (face traseira, tela a ~1,50 m)"}


def _um(ax, partes, titulo):
    cam = Cam(-40, 20)
    lim = desenhar(ax, partes, cam, bias=BIAS)
    ax.set_xlim(lim[0][0] - 30, lim[1][0] + 30)
    ax.set_ylim(lim[0][1] - 20, lim[1][1] + 40)
    ordem = [k for k in partes if k not in ("totem", "tela_gravacao")]
    for i, k in enumerate(ordem, 1):
        v = cam.xy(partes[k][0].vertices)
        pt = v[v[:, 1].argmax()] + (0, 14)     # logo acima do ponto mais alto da peca na tela
        ax.text(*pt, str(i), fontsize=10, fontweight="bold", color="#b3261e", ha="center", va="center", zorder=11,
                bbox=dict(boxstyle="circle,pad=0.2", fc="white", ec="#b3261e", lw=0.8))
    nomes = [f"{i}. {k.replace('_', ' ')}" for i, k in enumerate(ordem, 1)]
    cols = 2
    txt = "\n".join("     ".join(nomes[j:j + cols]) for j in range(0, len(nomes), cols))
    ax.text(0.5, -0.01, txt, transform=ax.transAxes, ha="center", va="top", fontsize=8.5, color=INK)
    ax.set_title(titulo, fontsize=12, color=INK)


def explodida(locais, pasta):
    fig, axs = plt.subplots(1, 2, figsize=(17, 9.8), facecolor="white", gridspec_kw={"width_ratios": [1.15, 1]})
    for ax, u in zip(axs, ("sup", "leit")):
        _um(ax, montagem.unidade_explodida(locais, u), TITULOS[u])
    fig.suptitle("REDESIGN: vista explodida das duas unidades (sanduíche de chapas + barras M6, sem furar o totem)", fontsize=14, color=INK)
    fig.savefig(pasta / "explodida.png", dpi=140, bbox_inches="tight")
    plt.close(fig)
