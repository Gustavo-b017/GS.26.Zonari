"""SANDUICHE DE CHAPAS (fixacao sem furar o totem): volumes 3D para montagem/render + geometria 2D compartilhada com o laser (laser.py).
Leitura: placa_rota (frente) + chapa_traseira (carrega a caixa) + 4 barras M6. Superior ("chapeu"): chapeu_topo (horizontal) + 2 chapas verticais curtas (U invertido,
uniao por linguetas/rasgos) + 4 barras M6. Coordenadas locais da unidade (+X = para fora do totem; z=0 no centro da caixa); a leitura e girada 180 graus na montagem."""
import parametros as p
from geom import D, U, box, cyl
import pecas_superior as sup

XIN = p.TOTEM_P / 2 + p.EVA_E                 # face de dentro da chapa (secao nominal)
XOUT = XIN + p.LASER_E
TAB_Y, TAB_W = (-60.0, 60.0), 30.0            # linguetas das chapas verticais (Y do centro e largura)
SLOT_X = (p.TOTEM_P_MIN / 2 + p.EVA_E - 0.1, p.TOTEM_P_MAX / 2 + p.EVA_E + p.LASER_E + 0.1)   # rasgo no chapeu: acomoda a chapa vertical para P de 60 a 80 (TOTEM_P_MIN/MAX)
BARRAS_Y = (-p.BARRA_Y, p.BARRA_Y)
BARRA_Z_VERT = tuple(z - p.VERT_Z0 for z in p.BARRA_Z_SUP)                  # z dentro da chapa vertical (0 = base)
# furos do chapeu_topo: (x, y, diametro) no plano X,Y do chapeu
CAP_FUROS = [(sup.XC_E + sx * sup.FURO_BASE[0], sy * sup.FURO_BASE[1], p.M3_FURO) for sx in (-1, 1) for sy in (-1, 1)] \
    + [(p.XL_LED, s * sup.LED_PORCA_Y, p.M3_FURO) for s in (-1, 1)] + [(p.XL_LED, 0.0, 10.0), (sup.XP_E - 15, 0.0, 10.0)]


def _placa(xa, xb, z0, z1, furos):
    """Chapa (x de xa a xb, largura PLACA_W, z local de z0 a z1) com furos passantes em X: lista (y, z, diametro)."""
    m = box((xb - xa, p.PLACA_W, z1 - z0), c=((xa + xb) / 2, 0, (z0 + z1) / 2))
    return D(m, *[cyl(d / 2, xb - xa + 2, c=((xa + xb) / 2, y, z), axis="x", n=16) for y, z, d in furos])


def _barras(zs):
    return U(*[cyl(p.BARRA_D / 2, p.BARRA_L, c=(0, y, z), axis="x", n=16) for y in BARRAS_Y for z in zs])


def leitura():
    """Chapas e barras da unidade de leitura (z local = mundo - Z_TELA_C)."""
    zb = [z - p.Z_TELA_C for z in p.BARRA_Z_LEIT]
    rods = [(y, z, p.M6_FURO) for y in BARRAS_Y for z in zb]
    z0, z1 = p.PLACA_Z0 - p.Z_TELA_C, p.PLACA_Z1 - p.Z_TELA_C
    return {"chapa_traseira": _placa(XIN, XOUT, z0, z1, rods + [(y, z, p.M3_FURO) for y, z in p.PAD_FUROS]),
            "placa_rota": _placa(-XOUT, -XIN, z0, z1, rods), "barras": _barras(zb)}


def _vertical(sinal):
    z0, z1 = p.VERT_Z0 - p.Z_SUP_C, p.TOTEM_A - p.Z_SUP_C
    xa, xb = (XIN, XOUT) if sinal > 0 else (-XOUT, -XIN)
    m = _placa(xa, xb, z0, z1, [(y, z0 + zz, p.M6_FURO) for y in BARRAS_Y for zz in BARRA_Z_VERT])
    return U(m, *[box((p.LASER_E, TAB_W, p.CAP_E + 0.5), c=((xa + xb) / 2, y, z1 + (p.CAP_E + 0.5) / 2 - 0.25)) for y in TAB_Y])


def superior():
    """Chapeu horizontal + 2 chapas verticais + barras (z local = mundo - Z_SUP_C)."""
    zc = p.TOTEM_A - p.Z_SUP_C
    cap = box((p.CAP_X1 - p.CAP_X0, p.CAP_Y, p.CAP_E), c=((p.CAP_X0 + p.CAP_X1) / 2, 0, zc + p.CAP_E / 2))
    cortes = [cyl(d / 2, p.CAP_E + 2, c=(x, y, zc + p.CAP_E / 2), n=16) for x, y, d in CAP_FUROS]
    cortes += [box((SLOT_X[1] - SLOT_X[0], TAB_W + 0.2, p.CAP_E + 2), c=(sx * (SLOT_X[0] + SLOT_X[1]) / 2, y, zc + p.CAP_E / 2)) for sx in (-1, 1) for y in TAB_Y]
    return {"chapeu_topo": D(cap, *cortes), "chapa_vertical_frente": _vertical(+1), "chapa_vertical_tras": _vertical(-1),
            "barras": _barras([p.TOTEM_A - p.Z_SUP_C - (p.VERT_H - zz) for zz in BARRA_Z_VERT])}
