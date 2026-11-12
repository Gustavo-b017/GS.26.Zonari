"""Monta ORIGINAL e REDESIGN (mundo = mm do chao em Z) e define as vistas explodidas.
Redesign = DUAS unidades no mesmo poste: LEITURA (tela a Z_TELA_C) e SUPERIOR (>= 2,4 m). Chaves do mundo: 'leit/<peca>', 'sup/<peca>'."""
import numpy as np
from trimesh import transformations as tf
import parametros as p
import abracadeira as ab
import pecas_leitura as lei
import pecas_superior as sup
import pecas_solar_espelho as se
from geom import cyl, mover, para_mesa, U
from extras3d import tela_gravacao
from teste_encaixe import TESTE_NOME, moldura_teste
from pecas_original import original_partes

COR = {"abracadeira_frente": "#4f6d8f", "abracadeira_tras": "#6f8bab", "calco_poste": "#d98a2b",
       "caixa_display": "#2f3a46", "painel_frontal": "#d9b77e", "moldura": "#1b1f24", "tela_gravacao": "#1b1f24",
       "caixa_eletronica": "#2f3a46", "tampa_eletronica": "#d9b77e", "cunha_solar": "#4f6d8f", "painel_solar": "#1f3f8f",
       "alojamento_led_pir": "#2f3a46", "espelho_moldura": "#2f3a46", "espelho": "#cfe3ee", "eletroduto": "#8a8f98"}
Z_UNID = {"leit": p.Z_TELA_C, "sup": p.Z_SUP_C}


def pecas_locais():
    """Pecas de cada unidade em coordenadas locais (z=0 meio da caixa). A abracadeira e o calco sao OS MESMOS meshes nas duas."""
    frente, tras = ab.abracadeira(+1), ab.abracadeira(-1)
    calco = U(ab.calco(+1), ab.calco(-1))
    comuns = {"abracadeira_frente": frente, "abracadeira_tras": tras, "calco_poste": calco}
    leit = {**comuns, "caixa_display": lei.caixa_display(), "painel_frontal": lei.painel_frontal(),
            "moldura": lei.moldura(), "tela_gravacao": tela_gravacao()}
    sp = {**comuns, "caixa_eletronica": sup.caixa_eletronica(), "tampa_eletronica": sup.tampa_eletronica(),
          "cunha_solar": mover(se.cunha_solar(), (ab.XF, 0, sup.Z_EL)), "painel_solar": mover(se.painel_solar(), (ab.XF, 0, sup.Z_EL)),
          "alojamento_led_pir": sup.alojamento_led_pir(), "espelho_moldura": se.espelho_moldura(), "espelho": se.espelho()}
    return {"leit": leit, "sup": sp}


def eletroduto():
    """Tubo metalico fino (so representacao): ao lado das orelhas, da altura do prensa-cabo da leitura ate o da superior."""
    z0, z1 = p.Z_TELA_C + 30, p.Z_SUP_C
    return cyl(p.CONDUITE_D / 2, z1 - z0, c=(0, p.CONDUITE_Y, (z0 + z1) / 2), n=32)


def redesign_partes(locais=None):
    locais = locais or pecas_locais()
    base = original_partes()
    partes = {"poste": base["poste"], "placa": base["placa"], "fixacao": base["fixacao"], "eletroduto": (eletroduto(), COR["eletroduto"])}
    for u, d in locais.items():
        for k, m in d.items():
            partes[f"{u}/{k}"] = (mover(m, (0, 0, Z_UNID[u])), COR[k])
    return partes


# deslocamentos da vista explodida (mm, no referencial local da unidade)
EXP_LEIT = {"abracadeira_tras": (-110, 0, 0), "abracadeira_frente": (60, 0, 0), "caixa_display": (130, 0, 0),
            "painel_frontal": (230, 0, 0), "tela_gravacao": (230, 0, 0), "calco_poste": (-30, 0, 0), "moldura": (300, 0, 0)}
EXP_SUP = {"abracadeira_tras": (-110, 0, 0), "abracadeira_frente": (60, 0, 0), "caixa_eletronica": (130, 0, 0),
           "tampa_eletronica": (230, 0, 0), "calco_poste": (-30, 0, 0), "cunha_solar": (130, 0, 130), "painel_solar": (130, 0, 215),
           "alojamento_led_pir": (130, 0, -130), "espelho_moldura": (130, -120, 0), "espelho": (130, -175, 0)}


def unidade_explodida(locais, u):
    """Unidade u ('leit'/'sup') com pecas deslocadas, em coords locais + trecho de poste. -> dict nome -> (mesh, cor)."""
    exp = EXP_LEIT if u == "leit" else EXP_SUP
    out = {k: (mover(m, exp[k]) if k in exp else m, COR[k]) for k, m in locais[u].items()}
    h = 330.0 if u == "leit" else 420.0
    out["poste"] = (cyl(p.POSTE_R, h, c=(0, 0, 0), n=64), "#b9bcc1")
    return out


def impressao(locais):
    """Pecas para FDM ja orientadas na mesa (nome -> mesh). Frente da moldura para BAIXO (sem suporte)."""
    L, S = locais["leit"], locais["sup"]
    ry = tf.rotation_matrix(-np.pi / 2, [0, 1, 0])    # frente (+X) para cima
    return {
        "abracadeira_frente": para_mesa(L["abracadeira_frente"]),
        "abracadeira_tras": para_mesa(L["abracadeira_tras"]),
        "calco_poste": para_mesa(ab.calco(+1)),
        "caixa_display": para_mesa(L["caixa_display"], ry),
        "moldura_display": para_mesa(L["moldura"], tf.rotation_matrix(np.pi / 2, [0, 1, 0])),   # piso frontal na mesa
        TESTE_NOME: moldura_teste(L["moldura"]),
        "caixa_eletronica": para_mesa(S["caixa_eletronica"], ry),
        "suporte_solar_inclinado": para_mesa(S["cunha_solar"]),
        "alojamento_led_pir": para_mesa(S["alojamento_led_pir"]),
        "moldura_espelho": para_mesa(S["espelho_moldura"], se.espelho_para_impressao()),
    }
