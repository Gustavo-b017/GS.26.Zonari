"""Renders da MAQUETE 1:10: montada (frente e traseira, com regua em mm e a marca do corte do totem), explodida e o kit (chapas DXF + pecas 3D)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import maquete3d as m3
import maquete_laser as ml
import parametros as p
import render_fab
from geom import box, mover
from laser_io import ajustar_chapa
from proj import Cam, INK, cota, cota_z, desenhar, janela, rotulo

S = p.ESCALA_MAQUETE
FRENTE, TRAS = Cam(-38, 14), Cam(142, 14)
COR = {"totem": "#8a6a55", "placa_rota": "#d9b77e", "chapa_traseira": "#c9a56c", "chapa_vertical_frente": "#c9a56c", "chapa_vertical_tras": "#c9a56c",
       "chapeu_topo": "#d9b77e", "barras": "#4a4f57", "display": "#2f3a46", "eletronica": "#3d4a5c", "led": "#2f3a46", "espelho": "#cfe3ee"}
ME = 2.5     # subdivisao fina (mm): pecas de poucos mm


def _cena(partes):
    out = {k: (m, COR[k]) for k, m in partes.items()}
    out["chao"] = (box((140, 120, 1.0), c=(0, 0, -p.MAQ_BASE[2] - 0.5)), "#e4e6e9")
    return out


def _altura(res):
    return max(m.bounds[1][2] for m in res["montada"].values())


def montada(res, pasta):
    h = _altura(res)
    fig, axs = plt.subplots(1, 2, figsize=(13, 9.5), facecolor="white")
    for ax, cam, tit in ((axs[0], FRENTE, "FRENTE: placa de rota, icones e chapeu"), (axs[1], TRAS, "TRASEIRA: unidade de leitura (tela)")):
        desenhar(ax, _cena(res["montada"]), cam, janela(cam, (0, 0, h / 2 - 8), 95, h + 40), max_edge=ME)
        cota_z(ax, cam, cam.xy((0, 0, 0))[0] - 42, (0, 0, 0), (0, 0, h), f"altura da maquete {h:.0f} mm")
        cota(ax, cam, (0, -p.MAQ_BASE[1] / 2, -p.MAQ_BASE[2]), (0, p.MAQ_BASE[1] / 2, -p.MAQ_BASE[2]), f"base {p.MAQ_BASE[1]:.0f} mm", (0, -6))
        ax.set_title(tit, fontsize=12, color=INK)
    c = FRENTE
    rotulo(axs[0], c, (p.TOTEM_P * S / 2, 0, p.MAQUETE_CORTE_Z0 * S), f"friso: altura encurtada\n(removido {p.MAQUETE_CORTE_Z0 / 1000:.2f}-{p.MAQUETE_CORTE_Z1 / 1000:.2f} m)", (c.xy((0, 0, 0))[0] + 32, c.xy((0, 0, 0))[1] + 12))
    rotulo(axs[0], c, (p.TOTEM_P * S / 2 + 2.0, 0, m3.zc(p.CAD_C) * S), "icones em relevo 0,4 mm", (c.xy((0, 0, 0))[0] + 32, c.xy((0, 0, 0))[1] + 78), fs=8)
    fig.suptitle(f"MAQUETE 1:10 montada | totem {p.TOTEM_L * S:g} x {p.TOTEM_P * S:g} mm, base {p.MAQ_BASE[0]:.0f} x {p.MAQ_BASE[1]:.0f} mm | chapas {p.CHAPA_MAQUETE_E:g} mm | pinos O{p.PINO_D_M:g} mm", fontsize=12, color=INK)
    fig.savefig(pasta / "maquete_montada.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


OFF = {"placa_rota": (22, 0, 0), "chapa_traseira": (-22, 0, 0), "display": (-44, 0, 0), "barras": (0, 0, 0),
       "chapa_vertical_frente": (22, 0, 6), "chapa_vertical_tras": (-22, 0, 6), "chapeu_topo": (0, 0, 18), "eletronica": (0, 0, 40),
       "led": (14, 0, -12), "espelho": (0, -26, 40)}


def explodida(res, pasta):
    h = _altura(res)
    fig, ax = plt.subplots(figsize=(11, 10), facecolor="white")
    partes = {k: (mover(m, OFF.get(k, (0, 0, 0))), COR[k]) for k, m in res["montada"].items()}
    desenhar(ax, partes, FRENTE, janela(FRENTE, (0, -6, h / 2 + 8), 150, h + 60), max_edge=ME)
    ordem = [k for k in res["montada"] if k != "totem"]
    nomes = [f"{i}. {k.replace('_', ' ')}" for i, k in enumerate(ordem, 1)]
    for i, k in enumerate(ordem, 1):
        v = FRENTE.xy(partes[k][0].vertices)
        pt = v[v[:, 1].argmax()] + (0, 3)
        ax.text(*pt, str(i), fontsize=9, fontweight="bold", color="#b3261e", ha="center", va="center", zorder=11, bbox=dict(boxstyle="circle,pad=0.2", fc="white", ec="#b3261e", lw=0.8))
    ax.text(0.5, -0.01, "     ".join(nomes[:5]) + "\n" + "     ".join(nomes[5:]) + "\n(0. totem com base e friso)", transform=ax.transAxes, ha="center", va="top", fontsize=8.5, color=INK)
    cota_z(ax, FRENTE, FRENTE.xy((0, 0, 0))[0] - 55, (0, 0, 0), (0, 0, m3.TOPO * S), f"totem encurtado {m3.TOPO * S:.0f} mm")
    ax.set_title("MAQUETE 1:10: vista explodida (pinos de arame O1 mm pelos furos laterais das chapas)", fontsize=12, color=INK)
    fig.savefig(pasta / "maquete_explodida.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def kit(res, pasta):
    itens = {n: (lambda t: (t[0], t[1], t[2]))(ajustar_chapa(f())) for n, f in ml.PECAS}
    render_fab.prancha(res["malhas"], itens, pasta, "maquete_kit.png", "Maquete 1:10 - KIT: peças 3D (acima) e chapas a laser de 1,5 mm (abaixo; vermelho = corte, preto = gravação)",
                       esp=p.CHAPA_MAQUETE_E, max_edge=ME, kit_set=set())


def renders(res, pasta):
    montada(res, pasta)
    explodida(res, pasta)
    kit(res, pasta)
