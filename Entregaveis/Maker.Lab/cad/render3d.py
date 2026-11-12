"""Renders 3D (projecao ortografica propria, ver proj.py): original, redesign (duas unidades), lado a lado."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import parametros as p
import pecas_leitura as lei
import pecas_solar_espelho as se
from extras3d import pessoa
from geom import box, cyl
from proj import Cam, INK, cota, cota_z, desenhar, janela, rotulo

CAM = Cam(-38, 14)
ZL, ZS = p.Z_TELA_C, p.Z_SUP_C
BIAS = {"tela_gravacao": 3.0}
XPL = p.PLACA_X0 + p.PLACA_E                # face frontal da placa
XFR = lei.XP + p.LASER_E + p.FOLGA + p.MOLD_E   # plano frontal da moldura


def _rot_placa(ax):
    cota(ax, CAM, (XPL, -p.PLACA_L / 2, p.Z_PLACA0), (XPL, p.PLACA_L / 2, p.Z_PLACA0), f"placa {p.PLACA_L:.0f} mm", (0, -45))
    cota(ax, CAM, (XPL, p.PLACA_L / 2, p.Z_PLACA0), (XPL, p.PLACA_L / 2, p.Z_PLACA1), f"{p.PLACA_A:.0f} mm", (55, 0))


def _y(z):
    return CAM.xy((0, 0, z))[1]


def _rot_redesign(ax, xl, xr):
    """Rotulos em colunas laterais (xl = coluna esquerda, ha=right; xr = coluna direita)."""
    rotulo(ax, CAM, se.CENTRO + (0, 0, ZS), f"espelho convexo D{p.ESPELHO_D:.0f}\npitch {p.ESP_PITCH:.0f}° p/ baixo, yaw {p.ESP_YAW:.0f}°", (xl, _y(ZS - 20)), "right")
    rotulo(ax, CAM, (lei.XF + p.SOL_X1 * 0.6, 0, ZS + p.EL_A / 2 + p.SOL_ZB - 8), f"painel solar ~3 W / 6 V\n{p.SOL_C:.0f}x{p.SOL_L:.0f} mm, {p.SOL_ANG:.0f}° ao norte", (xr, _y(ZS + 215)))
    rotulo(ax, CAM, (lei.XF + p.EL_P, 20, ZS), f"caixa eletrônica {p.EL_L:.0f}x{p.EL_A:.0f}x{p.EL_P:.0f}\nESP32 + 18650 + controlador", (xr, _y(ZS + 75)))
    rotulo(ax, CAM, (lei.XF + p.EL_P / 2, 0, ZS - p.EL_A / 2 - p.LED_A / 2), "LED + sensor PIR\n(aponta p/ calçada)", (xr, _y(ZS - 65)))
    rotulo(ax, CAM, (0, p.CONDUITE_Y, (ZL + ZS) / 2), f"eletroduto metálico Ø{p.CONDUITE_D:.0f}\n(cabo entre as unidades)", (xr, _y(2000)))
    rotulo(ax, CAM, (XPL, p.PLACA_L / 2 - 20, p.Z_PLACA0 + 60), "placa SPTrans (inalterada)", (xr, _y(p.Z_PLACA0 + 60)))
    rotulo(ax, CAM, (XFR, p.CX_L / 2 - 10, ZL + 40), f"tela e-ink 7,5\" ({p.EINK_VIS_L:.0f}x{p.EINK_VIS_A:.0f})\ncaixa reforçada {p.CX_L:.0f}x{p.CX_A:.0f}\ncentro a {ZL / 1000:.2f} m", (xr, _y(ZL + 70)))
    rotulo(ax, CAM, (-30, -p.COLAR_FURO_R - 5, ZL - 40), "abraçadeira + calço\n(própria da leitura)", (xl, _y(ZL - 80)), "right")
    rotulo(ax, CAM, (-30, -p.COLAR_FURO_R - 5, ZS - 40), "abraçadeira + calço\n(própria da superior)", (xl, _y(ZS - 150)), "right")


def _fig_orig(partes, pasta):
    w, h = 880, 560
    fig, ax = plt.subplots(figsize=(11, 11 * h / w + 0.6), facecolor="white")
    desenhar(ax, partes, CAM, janela(CAM, (60, 0, p.Z_PLACA0 + 260), w, h), bias=BIAS)
    _rot_placa(ax)
    ax.set_title(f"ORIGINAL: placa presa ao poste  |  poste Ø{p.POSTE_D:.0f} mm", fontsize=13, color=INK)
    fig.savefig(pasta / "original.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def _cena(partes, base_ate=0):
    out = {k: v for k, v in partes.items() if k != "poste"}
    out["poste"] = (cyl(p.POSTE_R, p.POSTE_Z1, c=(0, 0, p.POSTE_Z1 / 2), n=64), partes["poste"][1])
    out["chao"] = (box((1600, 1600, 20), c=(250, 0, -10)), "#e4e6e9")
    out["pessoa"] = (pessoa(330, 330), "#7d8590")
    return out


def _fig_red(partes, pasta):
    w, h = 1500, 1900
    zc = (p.POSTE_Z0 + p.POSTE_Z1) / 2
    fig, ax = plt.subplots(figsize=(9.5, 9.5 * h / w + 0.5), facecolor="white")
    lim = janela(CAM, (60, 0, zc), w, h)
    desenhar(ax, partes, CAM, lim, bias=BIAS)
    _rot_placa(ax)
    _rot_redesign(ax, -260, 290)
    ax.set_title(f"REDESIGN: duas unidades no mesmo poste  |  poste Ø{p.POSTE_D:.0f} mm", fontsize=13, color=INK)
    fig.savefig(pasta / "redesign.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def _alturas(ax, red):
    """Cotas verticais (coluna esquerda) + pessoa 1,70 m."""
    x0 = -380
    cota_z(ax, CAM, x0, (0, 0, 0), (0, 0, p.Z_PLACA0), f"base da placa {p.Z_PLACA0 / 1000:.2f} m")
    if red:
        cota_z(ax, CAM, x0 - 80, (0, 0, 0), (0, 0, ZL), f"centro da tela {ZL / 1000:.2f} m")
        cota_z(ax, CAM, x0 - 160, (0, 0, 0), (0, 0, p.Z_SUP0), f"unidade superior ≥ {p.Z_SUP0 / 1000:.2f} m")
    p3 = (330, 330, 0)
    cota_z(ax, CAM, CAM.xy((330, 330, 0))[0] + 260, p3, (330, 330, 1700), "pessoa 1,70 m")


def lado_a_lado(orig, red, pasta):
    fig, axs = plt.subplots(1, 2, figsize=(14, 12.5), facecolor="white")
    h = p.POSTE_Z1 + 150
    w = h * (axs[0].get_position().width * 14) / (axs[0].get_position().height * 12.5)
    for ax, partes, isred, t in ((axs[0], orig, False, "ORIGINAL: placa presa ao poste"), (axs[1], red, True, "REDESIGN: tela na altura dos olhos, eletrônica fora do alcance")):
        lim = janela(CAM, (150, 0, h / 2 - 60), w * 0.8, h)
        desenhar(ax, _cena(partes), CAM, lim, bias=BIAS)
        _alturas(ax, isred)
        ax.set_title(t, fontsize=13, color=INK)
        if isred:
            ax.annotate("alcance ≈ 2,2 m (ref.)", xy=(lim[0][0] + 250, _y(2200)), fontsize=8, color="#b3261e", va="bottom")
            ax.plot([lim[0][0] + 40, lim[1][0] - 40], [_y(2200)] * 2, color="#b3261e", lw=0.8, ls="--")
            ax.text(lim[1][0] - 50, _y(ZL), "tela ao nível dos olhos", ha="right", va="center", fontsize=9, color=INK,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#bbb"))
            ax.text(lim[1][0] - 50, _y(ZS + 100), "unidade superior\n(fora do alcance)", ha="right", va="center", fontsize=9, color=INK,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#bbb"))
    fig.text(0.5, 0.06, f"Mesmo enquadramento e escala nos dois lados | poste Ø{p.POSTE_D:.0f} mm | placa {p.PLACA_L:.0f}x{p.PLACA_A:.0f} mm | alturas de projeto (PADRAO até a medida de campo)",
             ha="center", fontsize=10, color="#555")
    fig.savefig(pasta / "lado_a_lado.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


def renders(orig, red, pasta):
    _fig_orig(orig, pasta)
    _fig_red(red, pasta)
    lado_a_lado(orig, red, pasta)
