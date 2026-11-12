"""Prancha de fabricacao: pecas impressas (isometrica + bounding box) e pecas de laser (vermelho corte / preto gravacao)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from shapely.geometry.polygon import orient

from proj import Cam, INK, desenhar

CAM = Cam(-35, 28)
COR = "#6f8bab"


def _aneis(g):
    for pg in getattr(g, "geoms", [g]):
        if pg.geom_type == "Polygon" and not pg.is_empty:
            yield list(pg.exterior.coords)
            for r in pg.interiors:
                yield list(r.coords)


def prancha(impressao, laser_itens, pasta):
    fig = plt.figure(figsize=(18, 13.5), facecolor="white")
    gs = fig.add_gridspec(3, 12, hspace=0.35, wspace=0.2, height_ratios=[1, 1, 0.95])
    for i, (nome, m) in enumerate(impressao.items()):
        r, c = divmod(i, 4)
        ax = fig.add_subplot(gs[r, c * 3:c * 3 + 3])
        desenhar(ax, {nome: (m, COR)}, CAM)
        e = m.extents
        ax.set_title(f"{nome}\n{e[0]:.0f} x {e[1]:.0f} x {e[2]:.0f} mm  |  {m.volume / 1000:.0f} cm³", fontsize=10.5, color=INK)
    for i, (nome, (itens, w, h)) in enumerate(laser_itens.items()):
        ax = fig.add_subplot(gs[2, i * 4:i * 4 + 4])
        for lay, g in itens:
            for a in _aneis(g):
                if lay == "CORTE":
                    ax.plot(*zip(*a), color="#e00000", lw=1.2)
                else:
                    pass
            if lay != "CORTE":
                for pg in getattr(g, "geoms", [g]):
                    if pg.geom_type != "Polygon" or pg.is_empty:
                        continue
                    rs = [np.array(r.coords) for r in (orient(pg).exterior, *orient(pg).interiors)]
                    v = np.concatenate(rs)
                    cd = np.concatenate([[Path.MOVETO] + [Path.LINETO] * (len(r) - 2) + [Path.CLOSEPOLY] for r in rs])
                    ax.add_patch(PathPatch(Path(v, cd), fc="black", ec="black", lw=0.2))
        ax.set_xlim(-5, w + 5); ax.set_ylim(-5, h + 5)
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"LASER: {nome}\n{w:.0f} x {h:.0f} mm (chapa 3 mm)", fontsize=10.5, color=INK)
    fig.suptitle("Fabricação: peças impressas 3D (FDM, isométrica) e peças a laser (vermelho = corte, preto = gravação)", fontsize=14, color=INK, y=0.95)
    fig.savefig(pasta / "fabricacao_pecas.png", dpi=110, bbox_inches="tight")
    plt.close(fig)
