"""MAQUETE 1:10 (3D): as pecas sao construidas em mm REAIS (coordenadas do mundo, trecho do totem encurtado, chapas de CHAPA_MAQUETE_E/ESCALA)
com formas SOLIDAS simplificadas (sem cavidades nem furos M3 internos; detalhes visiveis >= 0,8 mm na escala) e escaladas por ESCALA_MAQUETE na saida.
`pecas('kit')` = pecas separadas (chapas furadas, folga de EVA) | `pecas('bloco')` = chapas coladas no totem e pinos cheios, para fundir tudo em 1 corpo."""
import numpy as np
import trimesh
from trimesh import transformations as tf

import parametros as p
from geom import D, I, U, box, cyl, mover, prisma_xz, transformar

S = p.ESCALA_MAQUETE
E = p.CHAPA_MAQUETE_E / S                       # espessura da chapa (real): 15 mm
Z0, Z1 = p.MAQUETE_CORTE_Z0, p.MAQUETE_CORTE_Z1
PW = p.MAQ_PLACA_W / S                           # largura das chapas (real): 320 mm
PINO_R, FURO_R = p.PINO_D_M / S / 2, p.FURO_PINO_M / S / 2
MB = tuple(v / S for v in p.MAQ_BASE)            # base (real)
XF_SUP = p.XF_SUP
CAP_X0 = -(p.TOTEM_P_MAX / 2 + p.EVA_E + E + 12.0)       # chapeu: costas ate a frente (maior que o real: chapa mais grossa)
SLOT_X = (p.TOTEM_P_MIN / 2 + p.EVA_E - 1.0, p.TOTEM_P_MAX / 2 + p.EVA_E + E + 1.0)   # rasgo do chapeu: acomoda P de 60 a 80 (TOTEM_P_MIN/MAX)
TAB_W, TAB_Y = 30.0, (-60.0, 60.0)               # linguetas das chapas verticais (largura, y)
ROT_LEIT = tf.rotation_matrix(np.pi, [0, 0, 1])  # leitura na face traseira


def zc(z):
    """z real -> z da maquete (real, antes de escalar): o trecho Z0..Z1 some."""
    return z if z <= Z0 else z - (Z1 - Z0)


TOPO = zc(p.TOTEM_A)                              # topo do totem
Z_CAIXA_SUP = TOPO + E + p.EL_A / 2               # centro da caixa eletronica (sobre o chapeu)
Z_TELA = zc(p.Z_TELA_C)
PLACA_Z = (zc(p.PLACA_Z0), zc(p.PLACA_Z1))
VERT_Z = (zc(p.VERT_Z0), TOPO)
BARRA_Z_L = tuple(zc(z) for z in p.BARRA_Z_LEIT)
BARRA_Z_S = tuple(zc(z) for z in p.BARRA_Z_SUP)


def calota(r, f, sub=3):
    """Calota esferica convexa: base em z=0 (raio r), altura f."""
    rs = (r * r + f * f) / (2 * f)
    sph = trimesh.creation.icosphere(subdivisions=sub, radius=rs)
    sph.apply_translation((0, 0, f - rs))
    return I(sph, cyl(r, f, c=(0, 0, f / 2), n=48))


def base():
    return box(MB, c=(0, 0, -MB[2] / 2))


def corpo():
    """Totem MACICO encurtado; friso (ranhura) na altura do corte."""
    P, L = p.TOTEM_P, p.TOTEM_L
    friso = D(box((P + 2, L + 2, 10.0), c=(0, 0, Z0)), box((P - 12, L - 12, 12.0), c=(0, 0, Z0)))   # ranhura 1,0 x 0,6 mm: "altura encurtada"
    return D(box((P, L, TOPO), c=(0, 0, TOPO / 2)), friso)


def icones():
    """Icones em relevo (4 mm reais = 0,4 mm na escala): onibus e cadeirante."""
    xi = p.TOTEM_P / 2 + 1.5
    bus = cyl(p.BUS_D / 2, 5.0, c=(xi, 0, zc(p.BUS_C)), axis="x", n=48)
    cad = box((5.0, p.CAD_LADO, p.CAD_LADO), c=(xi, 0, zc(p.CAD_C)))
    return U(bus, cad)


def totem():
    return U(base(), corpo(), icones())


def _placa(xa, xb, z0, z1, zs, furos):
    m = box((xb - xa, PW, z1 - z0), c=((xa + xb) / 2, 0, (z0 + z1) / 2))
    if furos:
        m = D(m, *[cyl(FURO_R, xb - xa + 2, c=((xa + xb) / 2, y, z), axis="x", n=16) for y in (-p.BARRA_Y, p.BARRA_Y) for z in zs])
    return m


def chapas(folga, furos):
    xin = p.TOTEM_P / 2 + folga
    xout = xin + E
    out = {"placa_rota": _placa(xin, xout, PLACA_Z[0], PLACA_Z[1], BARRA_Z_L, furos),
           "chapa_traseira": _placa(-xout, -xin, PLACA_Z[0], PLACA_Z[1], BARRA_Z_L, furos)}
    for nome, (xa, xb) in (("chapa_vertical_frente", (xin, xout)), ("chapa_vertical_tras", (-xout, -xin))):
        m = _placa(xa, xb, VERT_Z[0], VERT_Z[1], BARRA_Z_S, furos)
        out[nome] = U(m, *[box((xb - xa, TAB_W, E), c=((xa + xb) / 2, y, VERT_Z[1] + E / 2 - 0.2)) for y in TAB_Y])
    cap = box((p.CAP_X1 - CAP_X0, p.CAP_Y, E), c=((p.CAP_X1 + CAP_X0) / 2, 0, TOPO + E / 2))
    if furos:
        sw = SLOT_X[1] - SLOT_X[0]
        cap = D(cap, *[box((sw, TAB_W + 2.0, E + 2), c=(sx * (SLOT_X[0] + SLOT_X[1]) / 2, y, TOPO + E / 2)) for sx in (-1, 1) for y in TAB_Y])
    out["chapeu_topo"] = cap
    return out


def barras():
    """Pinos de arame O1 mm (4 na leitura + 4 no topo), a +-BARRA_Y: fora da secao do totem."""
    L = 2 * (p.TOTEM_P / 2 + p.EVA_E + E) + 6.0
    return U(*[cyl(PINO_R, L, c=(0, y, z), axis="x", n=16) for y in (-p.BARRA_Y, p.BARRA_Y) for z in (*BARRA_Z_L, *BARRA_Z_S)])


JAN_PROF = 8.5                                   # profundidade do rebaixo da janela (real)


def display(folga):
    """Caixa do display + moldura com a JANELA da tela (rebaixo de 0,8 mm); local: +X = para fora do totem (girada 180 graus depois)."""
    xo = p.TOTEM_P / 2 + folga + E
    caixa = box((p.CX_P + 1.0, p.CX_L, p.CX_A), c=(xo + p.CX_P / 2 - 0.5, 0, 0))
    mold = box((20.0, p.CX_L + 20.0, p.CX_A + 20.0), c=(xo + p.CX_P + 9.0, 0, 0))
    jan = box((JAN_PROF, p.EINK_VIS_L, p.EINK_VIS_A), c=(xo + p.CX_P + 19.0 - 4.0, 0, 0))     # rebaixo de 8 mm na face frontal
    return D(U(caixa, mold), jan)


def tela(folga):
    """Lamina fina (0,5 mm) no fundo da janela do display, mesmas coordenadas de pecas() (girada, na altura da tela): superficie do e-ink."""
    xf = p.TOTEM_P / 2 + folga + E + p.CX_P + 19.0 - 4.0 - JAN_PROF / 2
    return mover(transformar(box((0.5, p.EINK_VIS_L, p.EINK_VIS_A), c=(xf + 0.25, 0, 0)), ROT_LEIT), (0, 0, Z_TELA))


def _na_rampa(m, s, y, A):
    """Caixa m (centrada na origem, x na rampa, z normal) levada ao ponto s da rampa (origem da cunha em 0,0,0); metade fica fora = sulco."""
    m = transformar(m, tf.rotation_matrix(A, [0, 1, 0]))
    m.apply_translation((s * np.cos(A), y, p.SOL_ZB - s * np.sin(A)))
    return m


def eletronica_caixa():
    return box((p.EL_P, p.EL_L, p.EL_A), c=(XF_SUP + p.EL_P / 2, 0, Z_CAIXA_SUP))


def painel_solar():
    """Cunha solar 23 graus + painel com celulas em baixo-relevo (3 colunas x 4 linhas), sobre a caixa."""
    A = np.radians(p.SOL_ANG)
    X1, W, HF, ZB, LS = p.SOL_X1, p.SOL_L + 2 * p.SOL_MARG, p.SOL_HF, p.SOL_ZB, p.SOL_C + 2 * p.SOL_MARG
    cunha = prisma_xz([(0, -1), (X1, -1), (X1, HF), (0, ZB)], -W / 2, W / 2)
    s0 = LS / 2
    cortes = [_na_rampa(box((p.SOL_C, 8.0, 8.0)), s0, y, A) for y in (-p.SOL_L / 6, p.SOL_L / 6)]                     # 2 sulcos longitudinais
    cortes += [_na_rampa(box((8.0, p.SOL_L, 8.0)), s0 + k * p.SOL_C, 0.0, A) for k in (-0.25, 0.0, 0.25)]            # 3 transversais
    cunha = D(cunha, *cortes)
    return mover(cunha, (XF_SUP, 0, Z_CAIXA_SUP + p.EL_A / 2 - 1.0))


def eletronica():
    return U(eletronica_caixa(), painel_solar())


def led_corpo():
    """Alojamento LED/PIR sob a aba do chapeu (fora do totem): bloco macico + cupula do PIR."""
    zb = TOPO - p.LED_A
    corpo = box((p.LED_P, p.LED_L, p.LED_A + 1.0), c=(p.XL_LED, 0, TOPO - p.LED_A / 2 + 0.5))
    cup = transformar(calota(p.PIR_D / 2, 8.0, 2), tf.rotation_matrix(np.pi, [1, 0, 0]))
    cup.apply_translation((p.XL_LED, p.PIR_Y, zb + 1.0))
    return U(corpo, cup)


def led_ponto():
    return cyl(4.0, 4.0, c=(p.XL_LED, p.LED_Y, TOPO - p.LED_A))


def led():
    return U(led_corpo(), led_ponto())


def espelho():
    """Espelho convexo com braco e base: disco (aro) + calota de 1 mm + braco de 1,2 mm de secao."""
    s, yaw = p.ESP_LADO, np.radians(p.ESP_YAW)
    ro, prof, be = p.ESP_D / 2 + p.FOLGA + 8.0, 12.0, 10.0
    u = np.array([np.sin(yaw), -s * np.cos(yaw), 0.0])
    tip = np.array([XF_SUP + 20.0, s * (p.EL_L / 2 + be + p.ESP_BRACO_L), p.ESP_DZ])
    centro = tip - (ro - 4.0) * u
    T = tf.translation_matrix(centro) @ tf.rotation_matrix(s * yaw, [0, 0, 1]) @ tf.rotation_matrix(np.pi / 2 + np.radians(p.ESP_PITCH), [0, 1, 0])
    disco = transformar(U(cyl(ro, prof, n=48), mover(calota(p.ESP_D / 2, p.ESP_FLECHA), (0, 0, prof / 2 - 0.5))), T)
    y0 = s * (p.EL_L / 2 + be - 1.0)
    braco = box((p.ESP_BRACO_S, abs(tip[1] - y0), p.ESP_BRACO_S), c=(tip[0], (y0 + tip[1]) / 2, p.ESP_DZ))
    base = box((30.0, be + 1.0, 50.0), c=(XF_SUP + 20.0, s * (p.EL_L / 2 + be / 2 - 0.5), p.ESP_DZ))
    return mover(U(disco, braco, base), (0, 0, Z_CAIXA_SUP))


def pecas(modo="kit"):
    """Pecas montadas (mm reais, antes de escalar). 'kit': chapas furadas a EVA_E do totem; 'bloco': chapas coladas e pinos cheios."""
    folga, furos = (p.EVA_E, True) if modo == "kit" else (0.0, False)
    return {"totem": totem(), **chapas(folga, furos), "barras": barras(),
            "display": mover(transformar(display(folga), ROT_LEIT), (0, 0, Z_TELA)),
            "eletronica": eletronica(), "led": led(), "espelho": espelho()}


def escalar(m):
    m = m.copy()
    m.apply_scale(S)
    return m


def monobloco():
    """Tudo fundido em 1 corpo, ja na escala."""
    return escalar(U(*pecas("bloco").values()))
