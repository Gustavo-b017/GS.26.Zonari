"""Prancha de fabricacao: pecas impressas (isometrica + bounding box) e pecas de laser (vermelho corte / preto gravacao)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import PathPatch, Rectangle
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


KIT = {"moldura_display", "painel_frontal_tela", "placa_rota"}   # kit minimo (fabricar agora)


def _destaque(ax):
    ax.add_patch(Rectangle((-0.02, -0.04), 1.04, 1.12, transform=ax.transAxes, fc="#fff1e0", ec="#e07b00", lw=2.2, zorder=-5, clip_on=False))


def _titulo(ax, txt, nome):
    kit = nome in KIT
    ax.set_title(("KIT MÍNIMO - " if kit else "") + txt, fontsize=10.5, color="#b85c00" if kit else INK, fontweight="bold" if kit else "normal", pad=14 if kit else 6)
    if kit:
        _destaque(ax)


def prancha(impressao, laser_itens, pasta):
    fig = plt.figure(figsize=(20, 15), facecolor="white")
    gs = fig.add_gridspec(3, 20, hspace=0.38, wspace=0.3, height_ratios=[1, 1, 0.95])
    for i, (nome, m) in enumerate(impressao.items()):
        r, c = divmod(i, 5)
        ax = fig.add_subplot(gs[r, c * 4:c * 4 + 4])
        desenhar(ax, {nome: (m, COR)}, CAM)
        e = m.extents
        _titulo(ax, f"{nome}\n{e[0]:.0f} x {e[1]:.0f} x {e[2]:.0f} mm  |  {m.volume / 1000:.0f} cm³", nome)
    cw = 20 // len(laser_itens)
    for i, (nome, (itens, w, h)) in enumerate(laser_itens.items()):
        ax = fig.add_subplot(gs[2, i * cw:i * cw + cw])
        for lay, g, _ in itens:
            if lay == "CORTE":
                for a in _aneis(g):
                    ax.plot(*zip(*a), color="#e00000", lw=1.2)
                continue
            for pg in getattr(g, "geoms", [g]):
                if pg.geom_type != "Polygon" or pg.is_empty:
                    continue
                rs = [np.array(r.coords) for r in (orient(pg).exterior, *orient(pg).interiors)]
                v = np.concatenate(rs)
                cd = np.concatenate([[Path.MOVETO] + [Path.LINETO] * (len(r) - 2) + [Path.CLOSEPOLY] for r in rs])
                ax.add_patch(PathPatch(Path(v, cd), fc="black", ec="black", lw=0.2))
        ax.set_xlim(-5, w + 5); ax.set_ylim(-5, h + 5)
        ax.set_aspect("equal"); ax.axis("off")
        _titulo(ax, f"LASER: {nome}\n{w:.0f} x {h:.0f} mm (chapa 3 mm)", nome)
    fig.suptitle("Fabricação: peças impressas 3D (FDM) e a laser (vermelho = corte, preto = gravação). Destaque laranja = KIT MÍNIMO a fabricar agora; demais = CAD completo (opcional)",
                 fontsize=13, color=INK, y=0.94)
    fig.savefig(pasta / "fabricacao_pecas.png", dpi=105, bbox_inches="tight")
    plt.close(fig)
