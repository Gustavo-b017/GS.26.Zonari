"""Renderizador ortografico proprio (matplotlib 2D): projeta malhas fechadas, descarta faces de costas e
ordena por profundidade (painter). Evita os artefatos de ordenacao do mplot3d. Coordenadas de tela em mm."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
from matplotlib.collections import PolyCollection
from matplotlib.colors import to_rgb

INK = "#1b1f24"
LUZ = np.array([0.55, -0.45, 0.70])
LUZ = LUZ / np.linalg.norm(LUZ)


class Cam:
    def __init__(self, az=-38.0, el=14.0):
        a, e = np.radians(az), np.radians(el)
        self.d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])   # alvo -> camera
        self.r = np.array([-np.sin(a), np.cos(a), 0.0])
        self.u = np.array([-np.sin(e) * np.cos(a), -np.sin(e) * np.sin(a), np.cos(e)])

    def xy(self, P):
        P = np.asarray(P, float)
        return np.stack([P @ self.r, P @ self.u], axis=-1)


# Relevos/decalques (icones, folha, gravacoes) apoiados numa face: o painter ordena pelo centroide de triangulos de tamanhos
# diferentes (face subdividida em 22 mm x relevo grande/fino), o que faz o relevo "furar" a face (z-fighting). Solucao unica
# e geral: relevo e base sao subdivididos igual (erro do centroide <= ~20 mm) e o relevo ganha DECAL_BIAS maior que esse erro.
DECAL = {"tela_gravacao", "placa_gravacao", "folha_horarios", "icone_cadeirante", "icone_onibus"}
DECAL_BIAS = 30.0


def triangulos(partes, cam, max_edge=22.0, bias=None):
    """-> (poligonos 2D, cores, profundidade) das faces voltadas para a camera."""
    bias = {**dict.fromkeys(DECAL, DECAL_BIAS), **(bias or {})}
    pol, cor, dep = [], [], []
    for nome, (m, c) in partes.items():
        nome = nome.split("/")[-1]          # chaves 'leit/caixa_display' -> 'caixa_display'
        if max_edge and nome != "pessoa" and m.extents.max() > max_edge:
            m = m.subdivide_to_size(max_edge=max_edge)
        n = m.face_normals
        f = (n @ cam.d) > 1e-4
        tri = m.triangles[f]
        sh = 0.42 + 0.58 * np.clip(n[f] @ LUZ, 0, 1)
        pol.append(cam.xy(tri))
        cor.append(np.clip(np.array(to_rgb(c)) * sh[:, None], 0, 1))
        dep.append(tri.mean(axis=1) @ cam.d + bias.get(nome, 0.0))
    return np.concatenate(pol), np.concatenate(cor), np.concatenate(dep)


def desenhar(ax, partes, cam, lim2=None, **kw):
    pol, cor, dep = triangulos(partes, cam, **kw)
    o = np.argsort(dep)
    ax.add_collection(PolyCollection(pol[o], facecolors=cor[o], edgecolors=cor[o], linewidths=0.3))
    if lim2 is None:
        lim2 = (pol.reshape(-1, 2).min(0), pol.reshape(-1, 2).max(0))
    ax.set_xlim(lim2[0][0], lim2[1][0])
    ax.set_ylim(lim2[0][1], lim2[1][1])
    ax.set_aspect("equal")
    ax.axis("off")
    return lim2


def janela(cam, centro3, w, h):
    """Janela de tela (mm) de w x h centrada na projecao de centro3."""
    c = cam.xy(centro3)
    return (c - (w / 2, h / 2), c + (w / 2, h / 2))


def cota(ax, cam, a, b, txt, off=(0, 0), fs=8, cor=INK):
    """Cota entre dois pontos 3D, deslocada em coordenadas de tela (mm)."""
    a2, b2, o = cam.xy(a), cam.xy(b), np.array(off, float)
    for q in (a2, b2):
        ax.plot(*zip(q, q + o), color="#888", lw=0.5, zorder=10)
    ax.annotate("", xy=a2 + o, xytext=b2 + o, zorder=10, arrowprops=dict(arrowstyle="<|-|>", color=cor, lw=1, mutation_scale=8))
    dx, dy = (b2 - a2)
    ang = np.degrees(np.arctan2(dy, dx))
    ang = ang + 180 if ang > 90 else ang - 180 if ang < -90 else ang
    mid = (a2 + b2) / 2 + o
    ax.text(*mid, txt, ha="center", va="center", rotation=ang, fontsize=fs, color=cor, zorder=11,
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.92))


def rotulo(ax, cam, alvo, txt, xy, ha="left", fs=8.5):
    """Texto em xy (tela, mm) com seta para o ponto 3D alvo."""
    ax.annotate(txt, xy=cam.xy(alvo), xytext=xy, ha=ha, va="center", fontsize=fs, color=INK, zorder=12,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#bbb", lw=0.5),
                arrowprops=dict(arrowstyle="-|>", color="#555", lw=0.8, shrinkA=0, shrinkB=1))


def cota_z(ax, cam, xs, a, b, txt, fs=8.5, cor=INK):
    """Cota VERTICAL entre os pontos 3D a e b, desenhada na coluna de tela xs (mm), com linhas-guia horizontais ate os pontos."""
    a2, b2 = cam.xy(a), cam.xy(b)
    for q in (a2, b2):
        ax.plot([q[0], xs], [q[1], q[1]], color="#999", lw=0.5, ls=(0, (3, 3)), zorder=9)
    ax.annotate("", xy=(xs, a2[1]), xytext=(xs, b2[1]), zorder=10, arrowprops=dict(arrowstyle="<|-|>", color=cor, lw=1, mutation_scale=8))
    ax.text(xs, (a2[1] + b2[1]) / 2, txt, ha="center", va="center", rotation=90, fontsize=fs, color=cor, zorder=11,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.95))
