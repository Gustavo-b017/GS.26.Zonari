"""Pranchas de peças para o PDF: laser (DXF -> PNG) e impressão 3D (STL, vista de topo -> PNG).
Lê fabricacao/ na hora de gerar, então acompanha qualquer mudança do CAD."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

RAIZ = Path(__file__).resolve().parent.parent
FAB = RAIZ / "fabricacao"


def _grade(n, colunas):
    linhas = -(-n // colunas)
    fig, eixos = plt.subplots(linhas, colunas, figsize=(colunas * 3.4, linhas * 3.1), facecolor="white")
    eixos = list(eixos.flat) if hasattr(eixos, "flat") else [eixos]
    for ax in eixos[n:]:
        ax.axis("off")
    return fig, eixos


def laser(destino: Path):
    """Uma prancha com todos os DXF de fabricacao/laser (corte em vermelho, gravação em preto)."""
    import ezdxf
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.config import BackgroundPolicy, Configuration
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend

    arqs = sorted((FAB / "laser").glob("*.dxf"))
    if not arqs:
        return None
    fig, eixos = _grade(len(arqs), min(3, len(arqs)))
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE)
    for ax, arq in zip(eixos, arqs):
        doc = ezdxf.readfile(arq)
        Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace())
        ax.set_title(arq.stem, fontsize=8)
        ax.set_aspect("equal")
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(destino, dpi=130)
    plt.close(fig)
    return destino


def impressao(destino: Path):
    """Prancha com a vista de topo (XY) de cada STL de fabricacao/impressao_3d, com as dimensões."""
    import trimesh

    arqs = sorted((FAB / "impressao_3d").glob("*.stl"))
    if not arqs:
        return None
    fig, eixos = _grade(len(arqs), 4)
    for ax, arq in zip(eixos, arqs):
        m = trimesh.load(arq)
        tri = m.vertices[:, :2][m.faces]
        ordem = m.triangles_center[:, 2].argsort()
        ax.add_collection(PolyCollection(tri[ordem], facecolors="#c9d3df", edgecolors="#33414f", linewidths=0.15))
        ax.autoscale()
        ax.set_aspect("equal")
        ax.axis("off")
        x, y, z = m.extents
        ax.set_title(f"{arq.stem}\n{x:.0f} x {y:.0f} x {z:.0f} mm", fontsize=7)
    fig.tight_layout()
    fig.savefig(destino, dpi=130)
    plt.close(fig)
    return destino
