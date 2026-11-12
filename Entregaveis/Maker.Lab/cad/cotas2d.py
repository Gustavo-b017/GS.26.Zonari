"""Vistas 2D cotadas (frontal + lateral) a partir da projecao das malhas. Fundo claro."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection
from matplotlib.colors import to_rgb
from matplotlib.patches import Arc

import parametros as p
import pecas_leitura as m1
import pecas_solar_espelho as m2

INK = "#1b1f24"
# (eixo horizontal, eixo vertical, eixo de profundidade, sentido: +1 = maior valor fica mais perto do observador)
VISTAS = {"frontal": (1, 2, 0, +1), "lateral": (0, 2, 1, -1)}   # frontal: de +X; lateral: de -Y (lado do espelho)


def lims(partes_list, margem=25):
    lo = np.min([m.bounds[0] for pt in partes_list for m, _ in pt.values()], axis=0) - margem
    hi = np.max([m.bounds[1] for pt in partes_list for m, _ in pt.values()], axis=0) + margem
    return lo, hi


def vista(ax, partes, nome):
    h, v, d, s = VISTAS[nome]
    pol, cor, prof = [], [], []
    n_view = np.zeros(3)
    n_view[d] = s
    for m, c in partes.values():
        m = m.subdivide_to_size(max_edge=25) if m.extents.max() > 25 else m
        f = (m.face_normals @ n_view) > -1e-4     # descarta faces de costas (malhas fechadas)
        tri = m.triangles[f]
        pol.append(tri[:, :, [h, v]])
        sh = 0.55 + 0.45 * np.clip(m.face_normals[f] @ n_view, 0, 1)
        cor.append(np.clip(np.array(to_rgb(c)) * sh[:, None], 0, 1))
        prof.append(s * tri[:, :, d].mean(axis=1))
    pol, cor, prof = np.concatenate(pol), np.concatenate(cor), np.concatenate(prof)
    o = np.argsort(prof)
    ax.add_collection(PolyCollection(pol[o], facecolors=cor[o], edgecolors=cor[o], linewidths=0.3))
    ax.set_aspect("equal")
    ax.set_facecolor("white")
    ax.axis("off")


def cota(ax, a, b, txt, off, rot=None, fs=9):
    """Cota linear em mm entre a e b (2D), deslocada por off."""
    a, b, off = np.array(a, float), np.array(b, float), np.array(off, float)
    ax.plot(*zip(a, a + off * 1.08), color="#888", lw=0.5)
    ax.plot(*zip(b, b + off * 1.08), color="#888", lw=0.5)
    ax.annotate("", xy=a + off, xytext=b + off, arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1, mutation_scale=9))
    mid = (a + b) / 2 + off
    if rot is None:
        rot = 90 if abs(b[1] - a[1]) > abs(b[0] - a[0]) else 0
    ax.text(*mid, txt, ha="center", va="center", rotation=rot, fontsize=fs, color=INK,
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))


def _base(ax, nome):
    r = p.POSTE_R
    if nome == "frontal":
        cota(ax, (p.PLACA_L / 2, p.Z_PLACA0), (p.PLACA_L / 2, p.Z_PLACA1), f"{p.PLACA_A:.0f}", (60, 0))
        cota(ax, (-p.PLACA_L / 2, p.Z_PLACA0), (p.PLACA_L / 2, p.Z_PLACA0), f"placa {p.PLACA_L:.0f}", (0, -40))
        cota(ax, (-r, p.POSTE_Z0 + 30), (r, p.POSTE_Z0 + 30), f"poste Ø{p.POSTE_D:.0f} (circ. {p.POSTE_CIRC:.0f})", (0, -22))
    else:
        cota(ax, (-r, p.POSTE_Z0 + 30), (r, p.POSTE_Z0 + 30), f"Ø{p.POSTE_D:.0f}", (0, -22))
        cota(ax, (r, p.Z_PLACA0 + 30), (p.PLACA_X0, p.Z_PLACA0 + 30), f"{p.PLACA_AFAST:.0f}", (0, -22))
        ax.annotate(f"chapa {p.PLACA_E:.0f}", xy=(p.PLACA_X0 + 1, p.Z_PLACA0 + 150), xytext=(p.PLACA_X0 + 60, p.Z_PLACA0 + 150),
                    arrowprops=dict(arrowstyle="-", color=INK), fontsize=9, va="center", color=INK)
    ax.text(0, p.POSTE_Z0 - 38,
            f"base da placa: {p.ALTURA_INSTALACAO:.0f} mm do chão (z=0 fora do corte)", fontsize=8, color="#555", ha="center")


def _nivel(ax, z, txt, x0, x1):
    ax.plot([x0, x1], [z, z], color="#b3261e", lw=0.8, ls="--")
    ax.text(x0 + 5, z - 6, txt, ha="left", va="top", fontsize=8.5, color="#b3261e")


def _redesign(ax, nome):
    zl, zs = p.Z_TELA_C, p.Z_SUP_C
    zt, zb = zs + p.EL_A / 2 + p.SOL_ZB, zs - p.EL_A / 2 - p.LED_A
    xf = m1.XF
    if nome == "frontal":
        _nivel(ax, zl, f"centro da tela: {zl:.0f} mm", -340, 340)
        _nivel(ax, p.Z_SUP0, f"base da unid. superior: {p.Z_SUP0:.0f} mm", -340, 340)
        cota(ax, (-p.CX_L / 2, zl + p.CX_A / 2), (p.CX_L / 2, zl + p.CX_A / 2), f"caixa {p.CX_L:.0f}", (0, 28), fs=8)
        cota(ax, (p.CX_L / 2, zl - p.CX_A / 2), (p.CX_L / 2, zl + p.CX_A / 2), f"{p.CX_A:.0f}", (30, 0), fs=8)
        cota(ax, (-p.EINK_VIS_L / 2, zl), (p.EINK_VIS_L / 2, zl), f"tela {p.EINK_VIS_L:.0f} x {p.EINK_VIS_A:.0f}", (0, 0), fs=8)
        cota(ax, (p.EL_L / 2, zs - p.EL_A / 2), (p.EL_L / 2, zs + p.EL_A / 2), f"caixa {p.EL_L:.0f} x {p.EL_A:.0f}", (50, 0), fs=8)
        yc = m2.CENTRO[1]
        cota(ax, (yc - p.ESPELHO_D / 2, zs + p.ESPELHO_D / 2 + 5), (yc + p.ESPELHO_D / 2, zs + p.ESPELHO_D / 2 + 5), f"espelho Ø{p.ESPELHO_D:.0f}", (0, 20), fs=8)
        cota(ax, (p.PLACA_L / 2 + 20, p.Z_PLACA1), (p.PLACA_L / 2 + 20, p.Z_SUP0), f"{p.Z_SUP0 - p.Z_PLACA1:.0f}", (110, 0), fs=7)
        cota(ax, (-p.PLACA_L / 2 - 20, zl + p.CX_A / 2), (-p.PLACA_L / 2 - 20, p.Z_PLACA0), f"{p.Z_PLACA0 - zl - p.CX_A / 2:.0f}", (-30, 0), fs=8)
    else:
        xfr = xf + p.CX_P + p.LASER_E + p.FOLGA + p.MOLD_E
        cota(ax, (xf, zl - p.CX_A / 2), (xfr, zl - p.CX_A / 2), f"leitura {xfr - xf:.0f}", (0, -25), fs=8)
        cota(ax, (xf, zs - p.EL_A / 2 - p.LED_A), (xf + p.EL_P + p.EL_TAMPA_E, zs - p.EL_A / 2 - p.LED_A), f"eletrônica {p.EL_P + p.EL_TAMPA_E:.0f}", (0, -22), fs=8)
        cota(ax, (xf, zt + 5), (xf + m2.X1, zt + 5), f"{m2.X1:.0f}", (0, 25), fs=8)
        cota(ax, (xf + m2.X1 + 12, zs + p.EL_A / 2), (xf + m2.X1 + 12, zt), f"{m2.ZB:.0f}", (30, 0), fs=8)
        fx, fz = xf + m2.X1, zs + p.EL_A / 2 + p.SOL_HF
        ax.plot([fx, fx - 60], [fz, fz], "--", color=INK, lw=0.8)
        ax.add_patch(Arc((fx, fz), 90, 90, theta1=180 - p.SOL_ANG, theta2=180, color=INK, lw=1))
        ax.text(fx - 52, fz + 8, f"{p.SOL_ANG:.0f}°", fontsize=10, color=INK)
        cota(ax, (xf, zs - p.EL_A / 2 - p.LED_A), (xf, zs - p.EL_A / 2), f"LED/PIR {p.LED_A:.0f}", (140, 0), fs=8)


def gerar(partes, nome, extra, lim, pasta):
    wr = [lim[1][1] - lim[0][1] + 180, lim[1][0] - lim[0][0] + 180]
    fig, axs = plt.subplots(1, 2, figsize=(14, 13 * (lim[1][2] - lim[0][2] + 100) / sum(wr) + 1.2), facecolor="white", gridspec_kw={"width_ratios": wr})
    fig.subplots_adjust(left=0.01, right=0.99, wspace=0.04, top=0.93, bottom=0.04)
    for ax, v in zip(axs, ("frontal", "lateral")):
        vista(ax, partes, v)
        _base(ax, v)
        if extra:
            _redesign(ax, v)
        h = VISTAS[v][0]
        ax.set_xlim(lim[0][h] - 90, lim[1][h] + 90)
        ax.set_ylim(lim[0][2] - 60, lim[1][2] + 40)
        ax.set_title("Vista frontal (de +X)" if v == "frontal" else "Vista lateral (de -Y, lado do espelho)", fontsize=11, color=INK)
    fig.suptitle(f"{nome.upper()} - cotas em mm | poste Ø{p.POSTE_D:.0f} mm", fontsize=14, color=INK)
    fig.savefig(pasta / f"cotas_{nome}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
