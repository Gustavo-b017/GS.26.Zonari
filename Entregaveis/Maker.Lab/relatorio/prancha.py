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
MAQ = FAB / "maquete"   # maquete 1:10: só maquete_completa.stl é fabricada; o resto é opcional; impressao_3d/ e laser/ são produção em tamanho real


def _grade(n, colunas):
    linhas = -(-n // colunas)
    fig, eixos = plt.subplots(linhas, colunas, figsize=(colunas * 3.4, linhas * 3.1), facecolor="white")
    eixos = list(eixos.flat) if hasattr(eixos, "flat") else [eixos]
    for ax in eixos[n:]:
        ax.axis("off")
    return fig, eixos


def laser(destino: Path):
    """Uma prancha com todos os DXF da maquete (fabricacao/maquete; corte em vermelho, gravação em preto)."""
    import ezdxf
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.config import BackgroundPolicy, Configuration
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend

    arqs = sorted(MAQ.glob("*.dxf"))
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
    """Prancha com a vista de topo (XY) de cada STL da maquete (fabricacao/maquete), com as dimensões."""
    import trimesh

    arqs = sorted(MAQ.glob("*.stl"))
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
    """Tabela de pastas de fabricacao/: maquete (fabricada agora) primeiro, produção em tamanho real depois; maquete ou folha ausentes viram linha pendente."""
    fab = FAB
    linhas = ["| Pasta (link) | Arquivos |", "| --- | --- |"]
    arqs = sorted(MAQ.glob("*")) if MAQ.is_dir() else []
    linhas.append(f"| [maquete/]({repo_pasta}/fabricacao/maquete) (maquete 1:10: `maquete_completa.stl` é a peça fabricada; o resto é opcional) | "
                  + ("; ".join(_kb(f) for f in arqs) if arqs else "PENDENTE: pasta ainda não gerada pelo CAD") + " |")
    if (fab / "folha_fabricacao.pdf").is_file():
        linhas.append(f"| [folha_fabricacao.pdf]({repo_pasta}/fabricacao/folha_fabricacao.pdf) | 1 página da maquete |")
    else:
        linhas.append("| folha_fabricacao.pdf | PENDENTE: 1 página para o laboratório ainda não gerada |")
    for sub, rot in (("impressao_3d", "produção em tamanho real, STL, não fabricada"), ("laser", "produção em tamanho real, DXF e SVG, não fabricada")):
        fs = sorted((fab / sub).glob("*"))
        linhas.append(f"| [{sub}/]({repo_pasta}/fabricacao/{sub}) ({rot}) | " + "; ".join(_kb(f) for f in fs) + " |")
    return "\n".join(linhas)


def tabela_fab() -> str:
    """Tempos e massas: maquete (fabricacao/maquete/LEIA-ME.txt; só maquete_completa é fabricada); produção em tamanho real lida de fabricacao/LEIA-ME.txt. Fonte única, nada digitado."""
    linhas = ["| Peça | Processo | Dimensões (mm) | Tempo e massa (estimativa) |", "| --- | --- | --- | --- |"]
    n_ok = 0
    for arq in (MAQ / "LEIA-ME.txt", FAB / "LEIA-ME.txt"):
        if not arq.is_file():
            continue
        txt = arq.read_text(encoding="utf-8")
        achados = []
        for m in re.finditer(r"^\s+(\w+)\.stl: ([\d.]+ x [\d.]+ x [\d.]+) mm \| [\d.]+ cm3 \| (~[^,|]+), (~[\d.]+ g)", txt, re.M):
            achados.append((m.start(), m.group(1), "impressão 3D", m.group(2), f"{m.group(3)}, {m.group(4)}"))
        for m in re.finditer(r"^\s+(\w+)\.dxf/\.svg: ([\d.]+ x [\d.]+) mm \| corte [\d.]+ mm, gravacao [\d.]+ mm2 \| (~\d+ min)", txt, re.M):
            achados.append((m.start(), m.group(1), "laser", m.group(2), m.group(3)))
        for _, nome, proc, dim, tm in sorted(achados, key=lambda a: (a[1] != "maquete_completa", a[0])):
            suf = " (produção, tamanho real)" if arq != MAQ / "LEIA-ME.txt" else (" (FABRICADA)" if nome == "maquete_completa" else " (opcional, não fabricada)")
            linhas.append(f"| {nome}{suf} | {proc} | {dim} | {tm} |")
            n_ok += 1
    return "\n".join(linhas) if n_ok else "(tabela indisponível: ver especificação no Apêndice C)"
