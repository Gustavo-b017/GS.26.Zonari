"""Renders 3D (projecao ortografica propria, ver proj.py): original, redesign, lado a lado, explodida."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import parametros as p
import pecas_modulo as m1
import pecas_modulo2 as m2
from extras3d import pessoa
from geom import box, cyl
from proj import Cam, INK, cota, desenhar, janela, rotulo

CAM = Cam(-38, 14)
ZC = p.Z_CX_C
ZTOP = ZC + p.CX_A / 2 + m2.ZB
ZBOT = ZC - p.CX_A / 2 - p.LED_A
BIAS = {"tela_gravacao": 3.0}
XFR = m1.XP + p.LASER_E + p.MOLD_E          # plano da moldura
XPL = p.PLACA_X0 + p.PLACA_E                # face frontal da placa
Z_MEIO = (p.Z_PLACA0 + ZTOP) / 2


def _rot_placa(ax):
    """Cotas da placa (original e redesign): largura abaixo, altura na direita."""
    cota(ax, CAM, (XPL, -p.PLACA_L / 2, p.Z_PLACA0), (XPL, p.PLACA_L / 2, p.Z_PLACA0), f"placa {p.PLACA_L:.0f} mm", (0, -45))
    cota(ax, CAM, (XPL, p.PLACA_L / 2, p.Z_PLACA0), (XPL, p.PLACA_L / 2, p.Z_PLACA1), f"{p.PLACA_A:.0f} mm", (55, 0))


def _rot_modulo(ax, x0, x1):
    """Rotulos do modulo em colunas laterais (x0 = esquerda, x1 = direita; mm de tela), alturas distintas."""
    y = lambda z: CAM.xy((0, 0, z))[1]
    rotulo(ax, CAM, m2.CENTRO + (0, 0, ZC), f"espelho convexo Ø{p.ESP_D:.0f}\ninclinado {p.ESP_PITCH:.0f}° p/ baixo, giro {p.ESP_YAW:.0f}°", (x0, y(ZC + 40)), "right")
    rotulo(ax, CAM, (m1.XF + m2.X1 * 0.6, 0, ZTOP - 10), f"painel solar ~3 W / 6 V\n{p.SOL_C:.0f}x{p.SOL_L:.0f} mm, {p.SOL_ANG:.0f}° ao norte", (x1, y(ZTOP + 25)))
    rotulo(ax, CAM, (XFR, p.CX_L / 2 - 10, ZC + 30), f"caixa {p.CX_L:.0f}x{p.CX_A:.0f} mm\ntela e-ink 7,5\" ({p.EINK_VIS_L:.0f}x{p.EINK_VIS_A:.0f})", (x1, y(ZC + 10)))
    rotulo(ax, CAM, (m1.XC, 0, ZBOT + 10), "LED + sensor PIR", (x1, y(ZBOT - 5)))


def _fig_zoom(partes, red, nome, pasta):
    w, h = 880, 560
    fig, ax = plt.subplots(figsize=(11, 11 * h / w + 0.6), facecolor="white")
    lim = janela(CAM, (60, 0, (ZC + 5) if red else (p.Z_PLACA1 + 100)), w, h)
    desenhar(ax, partes, CAM, lim, bias=BIAS)
    if not red:
        _rot_placa(ax)
    else:
        _rot_modulo(ax, lim[0][0] + 150, lim[0][0] + w - 235)
    ax.set_title(("REDESIGN: módulo solar com e-ink, LED+PIR e espelho" if red else "ORIGINAL: placa presa ao poste")
                 + f"  |  poste Ø{p.POSTE_D:.0f} mm", fontsize=13, color=INK)
    fig.savefig(pasta / f"{nome}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def _cena_completa(partes):
    """Poste ate o chao + laje de chao + pessoa 1,70 m (escala)."""
    out = {k: v for k, v in partes.items() if k != "poste"}
    out["poste"] = (cyl(p.POSTE_R, p.POSTE_Z1, c=(0, 0, p.POSTE_Z1 / 2), n=64), partes["poste"][1])
    out["chao"] = (box((1500, 1500, 20), c=(250, -150, -10)), "#e4e6e9")
    out["pessoa"] = (pessoa(380, -420), "#7d8590")
    return out


def lado_a_lado(orig, red, pasta):
    fig = plt.figure(figsize=(18, 11), facecolor="white")
    zoom = janela(CAM, (60, 0, Z_MEIO - 20), 760, 990)
    for i, (t, partes, isred) in enumerate((("ORIGINAL: placa presa ao poste", orig, False), ("REDESIGN: módulo no poste", red, True))):
        x0 = 0.015 + 0.5 * i
        ctx = fig.add_axes([x0, 0.05, 0.15, 0.85])
        desenhar(ctx, _cena_completa(partes), CAM, janela(CAM, (150, -150, 1950), 1400, 4150), bias=BIAS)
        ctx.add_patch(Rectangle(zoom[0], *(zoom[1] - zoom[0]), fill=False, ec="#b3261e", lw=1.2))
        cota(ctx, CAM, (380, -420, 0), (380, -420, 1700), "pessoa 1,70 m", (-170, 0))
        cota(ctx, CAM, (XPL, p.PLACA_L / 2 + 120, 0), (XPL, p.PLACA_L / 2 + 120, p.Z_PLACA0), f"{p.ALTURA_INSTALACAO / 1000:.2f} m do chão", (300, 0))
        zm = fig.add_axes([x0 + 0.16, 0.12, 0.32, 0.74])
        desenhar(zm, partes, CAM, zoom, bias=BIAS)
        _rot_placa(zm)
        if isred:
            _rot_modulo(zm, zoom[0][0] + 215, zoom[1][0] - 235)
        zm.set_title(t, fontsize=14, color=INK, pad=10)
        zm.add_patch(Rectangle(zoom[0], *(zoom[1] - zoom[0]), fill=False, ec="#b3261e", lw=1.2))
    fig.text(0.5, 0.025, f"Mesmo enquadramento e escala nos dois lados (zoom na moldura vermelha) | poste Ø{p.POSTE_D:.0f} mm | placa {p.PLACA_L:.0f}x{p.PLACA_A:.0f} mm",
             ha="center", fontsize=10, color="#555")
    fig.savefig(pasta / "lado_a_lado.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


def explodida(partes_exp, pasta):
    """partes_exp ja deslocado; poste cortado so no trecho do modulo; sem placa."""
    cam = Cam(-40, 20)
    ps = {k: v for k, v in partes_exp.items() if k not in ("placa", "fixacao")}
    z0 = p.Z_PLACA1 - 20
    ps["poste"] = (cyl(p.POSTE_R, p.POSTE_Z1 - z0, c=(0, 0, (z0 + p.POSTE_Z1) / 2), n=64), ps["poste"][1])
    fig, ax = plt.subplots(figsize=(14, 9.5), facecolor="white")
    lim = desenhar(ax, ps, cam, bias=BIAS)
    ax.set_xlim(lim[0][0] - 40, lim[1][0] + 40)
    ax.set_ylim(lim[0][1] - 30, lim[1][1] + 40)
    ordem = [k for k in ps if k not in ("poste", "tela_gravacao")]
    for i, k in enumerate(ordem, 1):
        b = ps[k][0].bounds
        pt = cam.xy((b[0] + b[1]) / 2 + (0, 0, (b[1][2] - b[0][2]) / 2 + 14))
        ax.text(*pt, str(i), fontsize=11, fontweight="bold", color="#b3261e", ha="center", va="center", zorder=11,
                bbox=dict(boxstyle="circle,pad=0.2", fc="white", ec="#b3261e", lw=0.8))
    nomes = [f"{i}. {k.replace('_', ' ')}" for i, k in enumerate(ordem, 1)]
    meio = (len(nomes) + 1) // 2
    ax.text(0.5, -0.01, "      ".join(nomes[:meio]) + "\n" + "      ".join(nomes[meio:]), transform=ax.transAxes,
            ha="center", va="top", fontsize=9, color=INK)
    ax.set_title("REDESIGN: vista explodida do módulo", fontsize=14, color=INK)
    fig.savefig(pasta / "explodida.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def renders(orig, red, pasta):
    _fig_zoom(orig, False, "original", pasta)
    _fig_zoom(red, True, "redesign", pasta)
    lado_a_lado(orig, red, pasta)
