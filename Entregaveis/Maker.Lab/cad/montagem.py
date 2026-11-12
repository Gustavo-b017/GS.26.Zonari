"""Monta ORIGINAL e REDESIGN (mundo = mm do chao em Z) e define as vistas explodidas.
Redesign = DUAS unidades no mesmo totem, presas por SANDUICHE DE CHAPAS + barras (chapas.py): LEITURA (face TRASEIRA, tela a Z_TELA_C; placa de rota na frente)
e SUPERIOR ("chapeu" no topo). Chaves do mundo: 'leit/<peca>', 'sup/<peca>'."""
import numpy as np
from trimesh import transformations as tf
import parametros as p
import chapas
import pecas_leitura as lei
import pecas_superior as sup
import pecas_solar_espelho as se
from geom import box, cyl, mover, para_mesa, transformar
from extras3d import placa_gravacao, tela_gravacao
from teste_encaixe import TESTE_NOME, moldura_teste
from pecas_original import original_partes

MDF, ALU = "#d9b77e", "#9aa3ad"
COR = {"placa_rota": MDF, "placa_gravacao": "#3a2c1c", "chapa_traseira": "#c9a56c", "barras": "#6b6f76",
       "chapeu_topo": MDF, "chapa_vertical_frente": "#c9a56c", "chapa_vertical_tras": "#c9a56c",
       "caixa_display": "#2f3a46", "painel_frontal": MDF, "moldura": "#1b1f24", "tela_gravacao": "#1b1f24",
       "caixa_eletronica": "#2f3a46", "tampa_eletronica": MDF, "cunha_solar": "#4f6d8f", "painel_solar": "#1f3f8f",
       "alojamento_led_pir": "#2f3a46", "espelho_moldura": "#2f3a46", "espelho": "#cfe3ee", "eletroduto": "#8a8f98"}
Z_UNID = {"leit": p.Z_TELA_C, "sup": p.Z_SUP_C}
ROT_LEIT = tf.rotation_matrix(np.pi, [0, 0, 1])   # leitura na face traseira: gira 180 graus em Z (+X local = para fora do totem)


def pecas_locais():
    """Pecas de cada unidade em coordenadas locais (z=0 meio da caixa; +X = para fora do totem)."""
    rel = mover(transformar(placa_gravacao(), ROT_LEIT), (0, 0, -p.Z_TELA_C))   # relevo do mundo -> local da leitura
    leit = {**chapas.leitura(), "placa_gravacao": rel, "caixa_display": lei.caixa_display(), "painel_frontal": lei.painel_frontal(),
            "moldura": lei.moldura(), "tela_gravacao": tela_gravacao()}
    sp = {**chapas.superior(), "caixa_eletronica": sup.caixa_eletronica(), "tampa_eletronica": sup.tampa_eletronica(),
          "cunha_solar": mover(se.cunha_solar(), (sup.XF, 0, sup.Z_EL)), "painel_solar": mover(se.painel_solar(), (sup.XF, 0, sup.Z_EL)),
          "alojamento_led_pir": sup.alojamento_led_pir(), "espelho_moldura": se.espelho_moldura(), "espelho": se.espelho()}
    return {"leit": leit, "sup": sp}


def eletroduto():
    """Tubo metalico fino (so representacao) na face traseira: da altura do prensa-cabo da leitura ate a da superior."""
    z0, z1 = p.Z_TELA_C, p.Z_SUP_C
    return cyl(p.CONDUITE_D / 2, z1 - z0, c=(p.CONDUITE_X, p.CONDUITE_Y, (z0 + z1) / 2), n=32)


def no_mundo(m, u):
    """Malha local da unidade -> orientacao no totem (leitura girada para a face traseira)."""
    return transformar(m, ROT_LEIT) if u == "leit" else m


def redesign_partes(locais=None):
    locais = locais or pecas_locais()
    partes = {k: v for k, v in original_partes().items() if k != "folha_horarios"}     # a placa de rota substitui a folha de papel
    partes["eletroduto"] = (eletroduto(), COR["eletroduto"])
    for u, d in locais.items():
        for k, m in d.items():
            partes[f"{u}/{k}"] = (mover(no_mundo(m, u), (0, 0, Z_UNID[u])), COR[k])
    return partes


# deslocamentos da vista explodida (mm, no referencial local da unidade; +X = para fora do totem)
EXP_LEIT = {"placa_rota": (-120, 0, 0), "placa_gravacao": (-120, 0, 0), "chapa_traseira": (30, 0, 0), "barras": (0, 0, 0),
            "caixa_display": (110, 0, 0), "painel_frontal": (200, 0, 0), "tela_gravacao": (200, 0, 0), "moldura": (270, 0, 0)}
EXP_SUP = {"chapa_vertical_frente": (40, 0, -30), "chapa_vertical_tras": (-40, 0, -30), "chapeu_topo": (0, 0, 40), "barras": (0, 0, -30),
           "caixa_eletronica": (0, 0, 120), "tampa_eletronica": (110, 0, 120), "cunha_solar": (0, 0, 220), "painel_solar": (0, 0, 290),
           "alojamento_led_pir": (0, 0, -70), "espelho_moldura": (30, -90, 60), "espelho": (50, -140, 60)}


def unidade_explodida(locais, u):
    """Unidade u ('leit'/'sup') com pecas deslocadas, em coords locais + trecho de totem. -> dict nome -> (mesh, cor)."""
    exp = EXP_LEIT if u == "leit" else EXP_SUP
    out = {k: (mover(m, exp[k]) if k in exp else m, COR[k]) for k, m in locais[u].items()}
    z0, z1 = (p.PLACA_Z0 - 120 - p.Z_TELA_C, p.PLACA_Z1 + 30 - p.Z_TELA_C) if u == "leit" else (p.VERT_Z0 - 150 - p.Z_SUP_C, p.TOTEM_A - p.Z_SUP_C)
    out["totem"] = (box((p.TOTEM_P, p.TOTEM_L, z1 - z0), c=(0, 0, (z0 + z1) / 2)), "#8a6a55")
    return out


def impressao(locais):
    """Pecas para FDM ja orientadas na mesa (nome -> mesh). Frente da moldura para BAIXO (sem suporte)."""
    L, S = locais["leit"], locais["sup"]
    ry = tf.rotation_matrix(-np.pi / 2, [0, 1, 0])    # frente (+X) para cima
    return {
        "caixa_display": para_mesa(L["caixa_display"], ry),
        "moldura_display": para_mesa(L["moldura"], tf.rotation_matrix(np.pi / 2, [0, 1, 0])),   # piso frontal na mesa
        TESTE_NOME: moldura_teste(L["moldura"]),
        "caixa_eletronica": para_mesa(S["caixa_eletronica"], ry),
        "suporte_solar_inclinado": para_mesa(S["cunha_solar"]),
        "alojamento_led_pir": para_mesa(S["alojamento_led_pir"]),
        "moldura_espelho": para_mesa(S["espelho_moldura"], se.espelho_para_impressao()),
    }
