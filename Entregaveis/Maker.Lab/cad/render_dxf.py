"""Previa PNG dos DXF do kit (ezdxf.addons.drawing): corte em vermelho, gravacao em preto. Serve a conferencia e a folha de fabricacao."""
import matplotlib
matplotlib.use("Agg")
import ezdxf
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import Frontend, RenderContext, config
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend


def dxf_png(dxf, png, largura_pol=3.0, dpi=300):
    """Desenha o modelspace do DXF em png (fundo branco, escala igual)."""
    doc = ezdxf.readfile(dxf)
    fig = plt.figure(figsize=(largura_pol, largura_pol * 0.75), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    cfg = config.Configuration(background_policy=config.BackgroundPolicy.WHITE, color_policy=config.ColorPolicy.COLOR, min_lineweight=5, lineweight_scaling=4.0)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace())
    ax.set_aspect("equal")
    ax.autoscale()
    ax.axis("off")
    fig.savefig(png, dpi=dpi, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
