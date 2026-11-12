"""Pranchas de peças para o PDF: laser (DXF -> PNG) e impressão 3D (STL, vista de topo -> PNG), mais as tabelas de fabricação.
Lê fabricacao/ na hora de gerar, então acompanha qualquer mudança do CAD."""
import re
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


def _kb(f: Path) -> str:
    return f"{f.name} ({max(1, round(f.stat().st_size / 1024))} KB)"


def lista_arquivos(repo_pasta: str) -> str:
    """Tabela de pastas de fabricacao/ com link por pasta; kit_minimo ausente vira linha pendente."""
    fab = FAB
    linhas = ["| Pasta (link) | Arquivos |", "| --- | --- |"]
    kit = fab / "kit_minimo"
    arqs = sorted(kit.glob("*")) if kit.is_dir() else []
    linhas.append(f"| [kit_minimo/]({repo_pasta}/fabricacao/kit_minimo) (fabricar primeiro) | "
                  + ("; ".join(_kb(f) for f in arqs) if arqs else "PENDENTE: pasta ainda não gerada pelo CAD") + " |")
    if (fab / "folha_fabricacao.pdf").is_file():
        linhas.append(f"| [folha_fabricacao.pdf]({repo_pasta}/fabricacao/folha_fabricacao.pdf) | 1 página para o laboratório |")
    else:
        linhas.append("| folha_fabricacao.pdf | PENDENTE: 1 página para o laboratório ainda não gerada |")
    for sub, rot in (("impressao_3d", "CAD completo, STL"), ("laser", "CAD completo, DXF e SVG")):
        fs = sorted((fab / sub).glob("*"))
        linhas.append(f"| [{sub}/]({repo_pasta}/fabricacao/{sub}) ({rot}) | " + "; ".join(_kb(f) for f in fs) + " |")
    return "\n".join(linhas)


def tabela_fab() -> str:
    """Resume tempos e massas lendo fabricacao/LEIA-ME.txt (fonte única); kit mínimo marcado."""
    txt = (FAB / "LEIA-ME.txt").read_text(encoding="utf-8")
    corte = txt.find("CAD COMPLETO")
    linhas = ["| Peça | Processo | Dimensões (mm) | Tempo e massa (estimativa) |", "| --- | --- | --- | --- |"]
    achados = []
    for m in re.finditer(r"^\s+(\w+)\.stl: ([\d.]+ x [\d.]+ x [\d.]+) mm \| [\d.]+ cm3 \| (~[^,|]+), (~[\d.]+ g)", txt, re.M):
        achados.append((m.start(), m.group(1), "impressão 3D", m.group(2), f"{m.group(3)}, {m.group(4)}"))
    for m in re.finditer(r"^\s+(\w+)\.dxf/\.svg: ([\d.]+ x [\d.]+) mm \| corte \d+ mm, gravacao \d+ mm2 \| (~\d+ min)", txt, re.M):
        achados.append((m.start(), m.group(1), "laser", m.group(2), m.group(3)))
    for pos, nome, proc, dim, tm in sorted(achados, key=lambda a: (a[0] > corte, a[2] != "laser", a[0])):
        n = f"{nome} (kit)" if corte < 0 or pos < corte else nome
        linhas.append(f"| {n} | {proc} | {dim} | {tm} |")
    return "\n".join(linhas) if achados else "(tabela indisponível: ver especificação no Apêndice C)"
