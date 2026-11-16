"""Renders 3D (projecao ortografica propria, ver proj.py): original, redesign (frente e traseira), lado a lado (3 vistas)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import parametros as p
import pecas_leitura as lei
import pecas_superior as sup
import pecas_solar_espelho as se
from extras3d import pessoa
from geom import box, mover, transformar
from proj import Cam, INK, cota, cota_z, desenhar, janela, rotulo
from trimesh import transformations as tf

FRENTE, TRAS = Cam(-38, 14), Cam(142, 14)
ZL, ZS = p.Z_TELA_C, p.Z_SUP_C
BIAS = {"tela_gravacao": 3.0, "placa_gravacao": 3.0}
XF_T = p.TOTEM_P / 2
XFR = lei.XP + p.LASER_E + p.FOLGA + p.MOLD_E   # plano frontal (local) da moldura da leitura


def _y(cam, z):
    return cam.xy((0, 0, z))[1]


def _cota_totem(ax, cam):
    cota(ax, cam, (XF_T, -p.TOTEM_L / 2, 0), (XF_T, p.TOTEM_L / 2, 0), f"totem {p.TOTEM_L:.0f} mm", (0, -45))
    cota(ax, cam, (-XF_T, p.TOTEM_L / 2, 0), (XF_T, p.TOTEM_L / 2, 0), f"{p.TOTEM_P:.0f} mm", (0, -45))


def _rot_frente(ax, xl, xr):
    c = FRENTE
    rotulo(ax, c, se.CENTRO + (0, 0, ZS), f"espelho convexo D{p.ESPELHO_D:.0f}\npitch {p.ESP_PITCH:.0f}° p/ baixo, yaw {p.ESP_YAW:.0f}°", (xl, _y(c, ZS - 20)), "right")
    rotulo(ax, c, (sup.XF + p.SOL_X1 * 0.6, 0, ZS + p.EL_A / 2 + p.SOL_ZB - 8), f"painel solar ~3 W / 6 V\n{p.SOL_C:.0f}x{p.SOL_L:.0f} mm, {p.SOL_ANG:.0f}° ao norte", (xr, _y(c, ZS + 215)))
    rotulo(ax, c, (sup.XF + p.EL_P, 20, ZS), f"caixa eletrônica {p.EL_L:.0f}x{p.EL_A:.0f}x{p.EL_P:.0f}", (xr, _y(c, ZS + 75)))
    rotulo(ax, c, (p.XL_LED, 0, ZS - p.EL_A / 2 - p.CAP_E - p.LED_A / 2), "LED + sensor PIR\n(aponta p/ calçada)", (xr, _y(c, ZS - 65)))
    rotulo(ax, c, (0, 0, p.TOTEM_A + p.CAP_E), "chapéu (laser) + 2 chapas verticais\nem U, barras M6 pelos lados", (xl, _y(c, p.TOTEM_A - 60)), "right")
    rotulo(ax, c, (XF_T + p.EVA_E + p.LASER_E, 0, p.PLACA_Z0 + 250), "placa de rota (MDF 3 mm)\nsanduíche + barras M6, sem furar", (xr, _y(c, p.PLACA_Z0 + 250)))
    rotulo(ax, c, (XF_T + 1, 0, p.CAD_C), "ícone cadeirante\n(livre)", (xr, _y(c, p.CAD_C)))
    rotulo(ax, c, (XF_T + 1, 0, p.BUS_C), "ícone ônibus\n(livre)", (xr, _y(c, p.BUS_C - 20)))


def _rot_tras(ax, xl, xr):
    c = TRAS
    rotulo(ax, c, (-XFR, 0, ZL + 40), f"tela e-ink 7,5\" ({p.EINK_VIS_L:.0f}x{p.EINK_VIS_A:.0f})\ncaixa reforçada {p.CX_L:.0f}x{p.CX_A:.0f}\nface TRASEIRA, centro a {ZL / 1000:.2f} m", (xr, _y(c, ZL + 90)))
    rotulo(ax, c, (-(XF_T + p.EVA_E + p.LASER_E), 120, p.PLACA_Z0 + 30), f"chapa traseira + placa de rota\n(sanduíche, 4 barras M6x{p.BARRA_L:.0f})", (xl, _y(c, p.PLACA_Z0 - 40)), "right")
    rotulo(ax, c, (p.CONDUITE_X, p.CONDUITE_Y, (ZL + ZS) / 2), f"eletroduto metálico Ø{p.CONDUITE_D:.0f}\n(cabo entre as unidades)", (xr, _y(c, 2000)))


def _titulo(ax, t):
    ax.set_title(t, fontsize=13, color=INK)


def _cena(partes):
    out = dict(partes)
    out["chao"] = (box((1600, 1600, 20), c=(0, 0, -10)), "#e4e6e9")
    return out


def _pessoa(x, y, frente):
    m = pessoa(0, 0)
    if not frente:
        m = transformar(m, tf.rotation_matrix(3.141592653589793, [0, 0, 1]))
    return ("pessoa", (mover(m, (x, y, 0)), "#7d8590"))


def _fig_orig(partes, pasta):
    w, h = 880, 2700
    fig, ax = plt.subplots(figsize=(5.2, 5.2 * h / w * 0.55 + 0.6), facecolor="white")
    desenhar(ax, _cena({**partes, "pessoa": _pessoa(330, 330, True)[1]}), FRENTE, janela(FRENTE, (60, 0, 1300), w, h), bias=BIAS)
    _cota_totem(ax, FRENTE)
    _titulo(ax, f"ORIGINAL: totem retangular oco {p.TOTEM_L:.0f} x {p.TOTEM_P:.0f} mm")
    fig.savefig(pasta / "original.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def _fig_red(partes, pasta, cam, nome, rot, titulo, centro):
    w, h = 1500, 1500
    fig, ax = plt.subplots(figsize=(9.5, 9.5 * h / w + 0.5), facecolor="white")
    desenhar(ax, partes, cam, janela(cam, centro, w, h), bias=BIAS)
    rot(ax, -260, 290)
    _titulo(ax, titulo)
    fig.savefig(pasta / nome, dpi=150, bbox_inches="tight")
    plt.close(fig)


def _alturas(ax, cam, red):
    x0 = -380
    if red:
        cota_z(ax, cam, x0, (0, 0, 0), (0, 0, ZL), f"centro da tela {ZL / 1000:.2f} m")
        cota_z(ax, cam, x0 - 80, (0, 0, 0), (0, 0, p.TOTEM_A), f"topo do totem {p.TOTEM_A / 1000:.2f} m")
        cota_z(ax, cam, x0 - 160, (0, 0, 0), (0, 0, p.Z_SUP0), f"unidade superior desde {p.Z_SUP0 / 1000:.2f} m")
    else:
        cota_z(ax, cam, x0, (0, 0, 0), (0, 0, p.TOTEM_A), f"totem {p.TOTEM_A / 1000:.2f} m")


def lado_a_lado(orig, red, pasta):
    fig, axs = plt.subplots(1, 3, figsize=(20, 12.5), facecolor="white")
    h = p.Z_SUP_TOPO + 250
    w = h * 0.55
    vistas = ((axs[0], orig, False, FRENTE, "ORIGINAL (frente)"),
              (axs[1], red, True, FRENTE, "REDESIGN (frente): placa de rota e ícones livres"),
              (axs[2], red, True, TRAS, "REDESIGN (traseira): tela na altura dos olhos"))
    for ax, partes, isred, cam, t in vistas:
        sinal = 1 if cam is FRENTE else -1
        cena = _cena(partes)
        cena["pessoa"] = _pessoa(sinal * 330, sinal * 330, cam is FRENTE)[1]
        desenhar(ax, cena, cam, janela(cam, (0, 0, h / 2 - 60), w, h), bias=BIAS)
        _alturas(ax, cam, isred)
        _titulo(ax, t)
    fig.text(0.5, 0.06, f"Mesmo enquadramento e escala | totem {p.TOTEM_L:.0f}x{p.TOTEM_P:.0f}x{p.TOTEM_A:.0f} mm (medido com trena 2026-11-16) | alturas de projeto",
             ha="center", fontsize=10, color="#555")
    fig.savefig(pasta / "lado_a_lado.png", dpi=110, bbox_inches="tight")
    plt.close(fig)


def renders(orig, red, pasta):
    _fig_orig(orig, pasta)
    base = _cena(red)
    _fig_red(base, pasta, FRENTE, "redesign.png", _rot_frente, "REDESIGN (frente): unidade superior no topo, placa de rota, ícones livres", (60, 0, p.Z_SUP_C - 700))
    _fig_red(base, pasta, TRAS, "redesign_traseira.png", _rot_tras, "REDESIGN (traseira): unidade de leitura com tela a ~1,50 m", (-60, 0, 1500))
    lado_a_lado(orig, red, pasta)
