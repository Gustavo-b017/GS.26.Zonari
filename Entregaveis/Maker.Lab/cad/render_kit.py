"""kit_minimo.png: as 2 pecas do kit (painel_frontal_tela a laser + moldura_display impressa) montadas, separadas e cotadas."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import parametros as p
import pecas_leitura as lei
import teste_encaixe
from extras3d import tela_gravacao
from geom import mover
from proj import Cam, INK, cota, desenhar, janela

BIAS = {"tela_gravacao": 3.0}
ME = 5.0   # subdivisao fina: evita artefatos do painter nas faces grandes
XB = lei.XP - p.MOLD_LABIO                          # tras do aro da moldura
XT = lei.XP + p.LASER_E + p.FOLGA + p.MOLD_E        # frente da moldura
WO, HO = p.CX_L + 2 * p.FOLGA + 2 * p.MOLD_BORDA, p.CX_A + 2 * p.FOLGA + 2 * p.MOLD_BORDA


def _par(dx_painel=0.0):
    """Moldura (preta) e painel + tela gravada (MDF); o painel pode ser afastado (-X = para tras)."""
    return {"moldura": (lei.moldura(), "#1b1f24"), "painel_frontal": (mover(lei.painel_frontal(), (dx_painel, 0, 0)), "#d9b77e"),
            "tela_gravacao": (mover(tela_gravacao(), (dx_painel, 0, 0)), "#3b2a14")}


def _centro(cam, w, h, z=0.0):
    return janela(cam, ((XB + XT) / 2, 0, z), w, h)


def kit_minimo(pasta):
    fig, axs = plt.subplots(2, 2, figsize=(16, 12.5), facecolor="white")
    # A) montado, 3/4 frontal
    ca = Cam(-28, 14)
    desenhar(axs[0, 0], _par(), ca, _centro(ca, 330, 250), bias=BIAS, max_edge=ME)
    axs[0, 0].set_title("A) montado (protótipo da unidade de leitura)", fontsize=12, color=INK)
    # B) separado, visto por tras
    cb = Cam(205, 28)
    desenhar(axs[0, 1], _par(-110), cb, _centro(cb, 400, 300), bias={"tela_gravacao": -3.0}, max_edge=ME)
    axs[0, 1].set_title("B) separado, visto por trás: painel (laser) e rebaixo da moldura (impressa)", fontsize=12, color=INK)
    # C) frontal cotada
    cc = Cam(0, 0)
    ax = axs[1, 0]
    desenhar(ax, _par(), cc, _centro(cc, 330, 260), bias=BIAS, max_edge=ME)
    cota(ax, cc, (XT, -WO / 2, -HO / 2), (XT, WO / 2, -HO / 2), f"moldura {WO:.1f}", (0, -22))
    cota(ax, cc, (XT, WO / 2, -HO / 2), (XT, WO / 2, HO / 2), f"{HO:.1f}", (22, 0))
    cota(ax, cc, (XT, -p.EINK_VIS_L / 2, 0), (XT, p.EINK_VIS_L / 2, 0), f"janela {p.EINK_VIS_L:.1f} x {p.EINK_VIS_A:.2f}", (0, -(p.EINK_VIS_A / 2 + 14)), fs=8)
    cota(ax, cc, (XT, -p.PINO_DY, p.PINO_DZ), (XT, p.PINO_DY, p.PINO_DZ), f"furos M3 {2 * p.PINO_DY:.0f}", (0, 14), fs=8)
    cota(ax, cc, (XT, p.PINO_DY, -p.PINO_DZ), (XT, p.PINO_DY, p.PINO_DZ), f"{2 * p.PINO_DZ:.0f}", (20, 0), fs=8)
    ax.set_title(f"C) frente: painel {p.CX_L:.0f} x {p.CX_A:.0f} mm (corte a laser) dentro da moldura", fontsize=12, color=INK)
    # D) lateral cotada, separado
    cd = Cam(-90, 0)
    ax = axs[1, 1]
    desenhar(ax, _par(-40), cd, _centro(cd, 160, 230), bias=BIAS, max_edge=ME)
    xf = lei.XP + p.LASER_E + p.FOLGA
    zb = -HO / 2
    cota(ax, cd, (XB, 0, zb), (XT, 0, zb), f"moldura {XT - XB:.1f}", (0, -18))
    ax.text(XB + 3.65, HO / 2 + 14, f"rebaixo {xf - XB:.1f} (painel {p.LASER_E:.0f} + folga {p.FOLGA} + lábio {p.MOLD_LABIO:.0f})  |  piso {p.MOLD_E:.0f}",
            ha="center", va="bottom", fontsize=8, color=INK)
    cota(ax, cd, (lei.XP - 40, 0, -p.CX_A / 2), (lei.XP - 40 + p.LASER_E, 0, -p.CX_A / 2), f"painel {p.LASER_E:.0f}", (0, -40), fs=8)
    ax.set_title(f"D) lateral (painel afastado 40 mm): folga {p.FOLGA} mm por lado, lábio {p.MOLD_LABIO:.0f} mm", fontsize=12, color=INK)
    fig.suptitle("KIT MÍNIMO a fabricar: laser/painel_frontal_tela + impressao_3d/moldura_display (cotas em mm)", fontsize=14, color=INK)
    fig.savefig(pasta / "kit_minimo.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


def miniaturas(pasta):
    """kit_montado.png (moldura + painel, 3/4) e kit_teste_3d.png (canto de teste da moldura): imagens pequenas da folha de fabricacao."""
    ca = Cam(-28, 14)
    fig, ax = plt.subplots(figsize=(5, 3.8), facecolor="white")
    desenhar(ax, _par(), ca, _centro(ca, 330, 250), bias=BIAS, max_edge=ME)
    fig.savefig(pasta / "kit_montado.png", dpi=150, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(5, 3.8), facecolor="white")
    desenhar(ax, {"teste": (teste_encaixe.moldura_teste(lei.moldura()), "#1b1f24")}, Cam(-30, 35), None, max_edge=ME)
    fig.savefig(pasta / "kit_teste_3d.png", dpi=150, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
