"""Monta ORIGINAL e REDESIGN (mundo = mm do chao em Z) e define a vista explodida."""
import numpy as np
from trimesh import transformations as tf
import parametros as p
import pecas_modulo as m1
import pecas_modulo2 as m2
from geom import mover, para_mesa, transformar, U
from extras3d import tela_gravacao
from pecas_original import original_partes, poste, placa, fixacao, COR_POSTE, COR_PLACA, COR_FITA

COR = {"abracadeira_frente": "#4f6d8f", "abracadeira_tras": "#6f8bab", "caixa": "#2f3a46", "painel_frontal": "#d9b77e",
       "moldura": "#1b1f24", "calco_poste": "#d98a2b", "tela_gravacao": "#1b1f24", "cunha_solar": "#4f6d8f", "painel_solar": "#1f3f8f", "alojamento_led_pir": "#2f3a46",
       "espelho_moldura": "#2f3a46", "espelho": "#cfe3ee"}


def pecas_locais():
    """Pecas do modulo em coordenadas locais (z=0 meio da caixa)."""
    return {
        "abracadeira_frente": m1.abracadeira(+1), "abracadeira_tras": m1.abracadeira(-1),
        "calco_poste": U(m1.calco(+1), m1.calco(-1)), "tela_gravacao": tela_gravacao(),
        "caixa": m1.caixa(), "painel_frontal": m1.painel_frontal(), "moldura": m1.moldura(),
        "cunha_solar": mover(m2.cunha_solar(), (m1.XF, 0, m1.Z_CX)),
        "painel_solar": mover(m2.painel_solar(), (m1.XF, 0, m1.Z_CX)),
        "alojamento_led_pir": m1.alojamento_led_pir(),
        "espelho_moldura": m2.espelho_moldura(), "espelho": m2.espelho(),
    }


def redesign_partes(locais=None):
    locais = locais or pecas_locais()
    base = original_partes()
    partes = {"poste": base["poste"], "placa": base["placa"], "fixacao": base["fixacao"]}
    for k, m in locais.items():
        partes[k] = (mover(m, (0, 0, p.Z_CX_C)), COR[k])
    return partes


# deslocamentos da vista explodida (mm, mundo)
EXPLODE = {
    "abracadeira_tras": (-110, 0, 0), "abracadeira_frente": (60, 0, 0), "caixa": (130, 0, 0),
    "painel_frontal": (230, 0, 0), "tela_gravacao": (230, 0, 0), "calco_poste": (-30, 0, 0), "moldura": (290, 0, 0), "cunha_solar": (130, 0, 130),
    "painel_solar": (130, 0, 215), "alojamento_led_pir": (130, 0, -130),
    "espelho_moldura": (130, -120, 0), "espelho": (130, -175, 0),
}


def explodida(partes):
    out = {}
    for k, (m, c) in partes.items():
        out[k] = (mover(m, EXPLODE[k]) if k in EXPLODE else m, c)
    return out


def impressao(locais):
    """Pecas para FDM ja orientadas na mesa (nome -> mesh). Rotacao evita suporte onde da."""
    ry = tf.rotation_matrix(-np.pi / 2, [0, 1, 0])    # frente (+X) para cima
    return {
        "abracadeira_frente": para_mesa(locais["abracadeira_frente"]),
        "abracadeira_tras": para_mesa(locais["abracadeira_tras"]),
        "calco_poste": para_mesa(m1.calco(+1)),
        "suporte_solar_inclinado": para_mesa(locais["cunha_solar"]),
        "caixa_display": para_mesa(locais["caixa"], ry),
        "moldura_display": para_mesa(locais["moldura"], ry),
        "alojamento_led_pir": para_mesa(locais["alojamento_led_pir"]),
        "moldura_espelho": para_mesa(locais["espelho_moldura"], m2.espelho_para_impressao()),
    }
