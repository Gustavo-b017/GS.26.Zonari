"""UNIDADE SUPERIOR ("chapeu"): caixa de eletronica/bateria sobre o chapeu_topo (laser), tampa a laser e alojamento LED/PIR pendurado sob a aba do chapeu.
Cunha solar e espelho: pecas_solar_espelho.py. Chapas do sanduiche: chapas.py. Coordenadas locais: z=0 no meio da caixa; a caixa assenta no chapeu (z = -Z_EL - CAP_E).
"""
import parametros as p
from geom import U, D, box, cyl

XF = p.XF_SUP

XC_E = XF + p.EL_P / 2
XP_E = XF + p.EL_P
Z_EL = p.EL_A / 2
PINOS_E = [(sy * p.EL_PINO_DY, sz * p.EL_PINO_DZ) for sy in (-1, 1) for sz in (-1, 1)]
LED_PORCA_Y = p.LED_L / 2 + p.LED_ABA / 2     # parafusos do alojamento (+-Y)
FURO_BASE = (12.0, 40.0)                      # (dx, dy) dos 4 M3 caixa -> chapeu, em torno do centro da caixa
XL = p.XL_LED                                 # centro do alojamento LED/PIR (sob a aba do chapeu)
ZT_LED = -Z_EL - p.CAP_E                      # face de cima do alojamento = face de baixo do chapeu


def caixa_eletronica():
    """Casca aberta na frente (+X, fecha com a tampa a laser) com 4 pinos M3; furos: coluna da cinta, cunha solar (topo),
    alojamento LED/PIR (base), prensa-cabo +Y (eletroduto) e braco do espelho (-Y)."""
    ext = box((p.EL_P, p.EL_L, p.EL_A), c=(XC_E, 0, 0))
    interior = box((p.EL_P, p.EL_L - 2 * p.CX_E, p.EL_A - 2 * p.CX_E), c=(XC_E + p.CX_E, 0, 0))
    pinos = U(*[cyl(p.PINO_R, p.EL_P - p.CX_E, c=(XC_E + p.CX_E / 2, y, z), axis="x", n=24) for y, z in PINOS_E])
    m = U(D(ext, interior), pinos)
    cortes = [cyl(p.M3_PILOTO / 2, 14, c=(XP_E - 7, y, z), axis="x", n=16) for y, z in PINOS_E]
    for sy in (-1, 1):
        cortes.append(cyl(p.M3_FURO / 2, 2 * p.CX_E + 2, c=(XF + p.SOL_BOSS_X, sy * p.SOL_BOSS_Y, Z_EL), n=16))
    cortes.append(cyl(5, 2 * p.CX_E + 2, c=(XC_E, 0, Z_EL), n=16))      # passa-cabo do painel solar
    cortes += [cyl(p.M3_FURO / 2, 2 * p.CX_E + 2, c=(XC_E + sx * FURO_BASE[0], sy * FURO_BASE[1], -Z_EL), n=16) for sx in (-1, 1) for sy in (-1, 1)]   # M3 caixa -> chapeu
    cortes.append(cyl(5, 2 * p.CX_E + 2, c=(XP_E - 15, 0, -Z_EL), n=24))     # passa-cabo LED/PIR (sobe pelo furo do chapeu)
    cortes.append(cyl(p.PRENSA_D / 2, p.CX_E + 2, c=(XF + 22, p.EL_L / 2 - p.CX_E / 2, 0), axis="y", n=24))   # entrada do cabo do eletroduto
    ys = p.ESP_LADO * p.EL_L / 2
    for dx, dz in p.ESP_FUROS:
        cortes.append(cyl(p.M3_FURO / 2, 2 * p.CX_E + 2, c=(XF + dx, ys, dz), axis="y", n=16))
    return D(m, *cortes)


def tampa_eletronica():
    """Tampa a laser (3 mm) da caixa de eletronica; 4 furos M3 nos pinos. So volume para montagem/render (corte: laser.py)."""
    m = box((p.EL_TAMPA_E, p.EL_L, p.EL_A), c=(XP_E + p.EL_TAMPA_E / 2, 0, 0))
    return D(m, *[cyl(p.M3_FURO / 2, p.EL_TAMPA_E + 2, c=(XP_E + p.EL_TAMPA_E / 2, y, z), axis="x", n=16) for y, z in PINOS_E])


def alojamento_led_pir():
    """Copo pendurado sob a aba do chapeu (ao lado/atras da caixa, fora do totem): dome do PIR e LED no fundo (apontado para a calcada); aba com 2 furos M3 para o chapeu."""
    zt = ZT_LED
    zb = zt - p.LED_A
    corpo = box((p.LED_P, p.LED_L, p.LED_A), c=(XL, 0, (zt + zb) / 2))
    aba = box((p.LED_P, p.LED_L + 2 * p.LED_ABA, p.LED_FLANGE_E), c=(XL, 0, zt - p.LED_FLANGE_E / 2))
    m = U(corpo, aba)
    cav = box((p.LED_P - 2 * p.LED_PAREDE, p.LED_L - 2 * p.LED_PAREDE, p.LED_A - p.LED_PAREDE + 1),
              c=(XL, 0, zt + 1 - (p.LED_A - p.LED_PAREDE + 1) / 2))
    cortes = [cav, cyl(p.PIR_D / 2, p.LED_PAREDE + 2, c=(XL, p.PIR_Y, zb + 1), n=32),
              cyl(p.LED_D / 2, p.LED_PAREDE + 2, c=(XL, p.LED_Y, zb + 1), n=16)]
    cortes += [cyl(p.M3_FURO / 2, p.LED_FLANGE_E + 2, c=(XL, s * LED_PORCA_Y, zt - p.LED_FLANGE_E / 2), n=16) for s in (-1, 1)]
    return D(m, *cortes)
