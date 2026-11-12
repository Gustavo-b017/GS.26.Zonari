"""UNIDADE SUPERIOR (base >= 2,4 m, acima da placa): caixa de eletronica/bateria, tampa a laser e alojamento LED/PIR.
Cunha solar e espelho: pecas_solar_espelho.py. Fixada por abracadeira propria (abracadeira.py). Coordenadas locais: z=0 no meio da caixa."""
import parametros as p
from abracadeira import XF
from geom import U, D, box, cyl

XC_E = XF + p.EL_P / 2
XP_E = XF + p.EL_P
Z_EL = p.EL_A / 2
PINOS_E = [(sy * p.EL_PINO_DY, sz * p.EL_PINO_DZ) for sy in (-1, 1) for sz in (-1, 1)]
LED_PORCA_Y = p.LED_L / 2 + p.LED_ABA / 2     # parafusos do alojamento (+-Y)


def caixa_eletronica():
    """Casca aberta na frente (+X, fecha com a tampa a laser) com 4 pinos M3; furos: bloco da abracadeira, cunha solar (topo),
    alojamento LED/PIR (base), prensa-cabo +Y (eletroduto) e braco do espelho (-Y)."""
    ext = box((p.EL_P, p.EL_L, p.EL_A), c=(XC_E, 0, 0))
    interior = box((p.EL_P, p.EL_L - 2 * p.CX_E, p.EL_A - 2 * p.CX_E), c=(XC_E + p.CX_E, 0, 0))
    pinos = U(*[cyl(p.PINO_R, p.EL_P - p.CX_E, c=(XC_E + p.CX_E / 2, y, z), axis="x", n=32) for y, z in PINOS_E])
    m = U(D(ext, interior), pinos)
    cortes = [cyl(p.M3_PILOTO / 2, 14, c=(XP_E - 7, y, z), axis="x", n=24) for y, z in PINOS_E]
    cortes += [cyl(p.M3_FURO / 2, 2 * p.CX_E + 2, c=(XF + p.CX_E / 2, y, z), axis="x", n=24) for y, z in p.PAD_FUROS]
    for sy in (-1, 1):
        cortes.append(cyl(p.M3_FURO / 2, 2 * p.CX_E + 2, c=(XF + p.SOL_BOSS_X, sy * p.SOL_BOSS_Y, Z_EL), n=24))
        cortes.append(cyl(p.M3_FURO / 2, 2 * p.CX_E + 2, c=(XC_E, sy * LED_PORCA_Y, -Z_EL), n=24))
    cortes.append(cyl(5, 2 * p.CX_E + 2, c=(XC_E, 0, Z_EL), n=24))      # passa-cabo do painel solar
    cortes.append(cyl(5, 2 * p.CX_E + 2, c=(XC_E, 0, -Z_EL), n=24))     # passa-cabo LED/PIR
    cortes.append(cyl(p.PRENSA_D / 2, p.CX_E + 2, c=(XF + 22, p.EL_L / 2 - p.CX_E / 2, 0), axis="y", n=32))   # entrada do cabo do eletroduto
    ys = p.ESP_LADO * p.EL_L / 2
    for dx, dz in p.ESP_FUROS:
        cortes.append(cyl(p.M3_FURO / 2, 2 * p.CX_E + 2, c=(XF + dx, ys, dz), axis="y", n=24))
    return D(m, *cortes)


def tampa_eletronica():
    """Tampa a laser (3 mm) da caixa de eletronica; 4 furos M3 nos pinos. So volume para montagem/render (corte: laser.py)."""
    m = box((p.EL_TAMPA_E, p.EL_L, p.EL_A), c=(XP_E + p.EL_TAMPA_E / 2, 0, 0))
    return D(m, *[cyl(p.M3_FURO / 2, p.EL_TAMPA_E + 2, c=(XP_E + p.EL_TAMPA_E / 2, y, z), axis="x", n=24) for y, z in PINOS_E])


def alojamento_led_pir():
    """Copo sob a caixa: dome do PIR e LED no fundo (apontado para a calcada); aba com 2 furos M3 para a base da caixa."""
    zt = -Z_EL
    zb = zt - p.LED_A
    corpo = box((p.LED_P, p.LED_L, p.LED_A), c=(XC_E, 0, (zt + zb) / 2))
    aba = box((p.LED_P, p.LED_L + 2 * p.LED_ABA, p.LED_FLANGE_E), c=(XC_E, 0, zt - p.LED_FLANGE_E / 2))
    m = U(corpo, aba)
    cav = box((p.LED_P - 2 * p.LED_PAREDE, p.LED_L - 2 * p.LED_PAREDE, p.LED_A - p.LED_PAREDE + 1),
              c=(XC_E, 0, zt + 1 - (p.LED_A - p.LED_PAREDE + 1) / 2))
    cortes = [cav, cyl(p.PIR_D / 2, p.LED_PAREDE + 2, c=(XC_E, p.PIR_Y, zb + 1), n=48),
              cyl(p.LED_D / 2, p.LED_PAREDE + 2, c=(XC_E, p.LED_Y, zb + 1), n=24)]
    cortes += [cyl(p.M3_FURO / 2, p.LED_FLANGE_E + 2, c=(XC_E, s * LED_PORCA_Y, zt - p.LED_FLANGE_E / 2), n=24) for s in (-1, 1)]
    return D(m, *cortes)
