"""REDESIGN (1/2): abracadeira bipartida, caixa do display, moldura, painel frontal, alojamento LED/PIR.
Coordenadas LOCAIS do modulo: origem no eixo do poste, z=0 no meio da caixa (montagem.py sobe para Z_CX_C)."""
import numpy as np
import parametros as p
from geom import U, D, I, box, cyl

XF = p.X_FACE                       # face de tras da caixa
XC = XF + p.CX_P / 2                # centro da caixa em X
XP = XF + p.CX_P                    # face frontal da caixa (rebordo)
PINOS = [(sy * p.PINO_DY, sz * p.PINO_DZ) for sy in (-1, 1) for sz in (-1, 1)]
LED_PORCA_Y = p.LED_L / 2 + p.LED_ABA / 2     # parafusos do alojamento (+-Y)
Z_CX = p.CX_A / 2


def abracadeira(lado):
    """lado=+1: metade da frente (com bloco plano); lado=-1: metade de tras (com sextavados p/ porca)."""
    ro, ri, h, g = p.COLAR_FURO_R + p.COLAR_E, p.COLAR_FURO_R, p.COLAR_ALT, p.COLAR_GAP / 2
    ext = ro + p.ORELHA_E + 60
    metade = box((ext, 2 * (ro + p.ORELHA_L) + 60, h + 10), c=(lado * (g + ext / 2), 0, 0))
    luva = I(cyl(ro, h, n=96), metade)
    parts = [luva]
    ye = ro - 3 + (p.ORELHA_L + 3) / 2
    for s in (-1, 1):
        parts.append(box((p.ORELHA_E, p.ORELHA_L + 3, h), c=(lado * (g + p.ORELHA_E / 2), s * ye, 0)))
    if lado > 0:
        parts.append(box((XF - g, p.PAD_L, h), c=((XF + g) / 2, 0, 0)))
    m = U(*parts)
    cortes = [cyl(ri, h + 4, n=96)]
    for s in (-1, 1):
        for z in (-30, 30):
            cortes.append(cyl(p.M5_FURO / 2, p.ORELHA_E + 2, c=(lado * (g + p.ORELHA_E / 2), s * ye, z), axis="x"))
            if lado < 0:   # bolso sextavado da porca na face de tras da orelha
                nut = cyl(p.M5_PORCA_AF / 1.732 + p.FOLGA, 5, c=(-(g + p.ORELHA_E - 2), s * ye, z), axis="x", n=6)
                cortes.append(nut)
    if lado > 0:
        for y, z in p.PAD_FUROS:
            cortes.append(cyl(p.M3_PILOTO / 2, 16, c=(XF - 7, y, z), axis="x", n=24))
    return D(m, *cortes)


def calco(lado):
    """Meia-casca de TPU/EPDM entre poste e luva: preenche a diferenca (0 a ~20 mm) e da o aperto. Imprimir 2x."""
    ri = p.POSTE_R - p.CALCO_APERTO
    anel = D(cyl(p.CALCO_RE, p.CALCO_ALT, n=96), cyl(ri, p.CALCO_ALT + 2, n=96))
    return I(anel, box((p.CALCO_RE + 1, 2 * p.CALCO_RE + 2, p.CALCO_ALT + 2), c=(lado * (p.COLAR_GAP / 2 + (p.CALCO_RE + 1) / 2), 0, 0)))


def caixa():
    """Casca aberta na frente (+X); pinos de parafuso nos cantos; furos de fixacao."""
    ext = box((p.CX_P, p.CX_L, p.CX_A), c=(XC, 0, 0))
    interior = box((p.CX_P, p.CX_L - 2 * p.CX_E, p.CX_A - 2 * p.CX_E), c=(XC + p.CX_E, 0, 0))
    casca = D(ext, interior)
    pinos = U(*[cyl(p.PINO_R, p.CX_P - p.CX_E, c=(XC + p.CX_E / 2, y, z), axis="x", n=32) for y, z in PINOS])
    xq1 = XP - p.EINK_RECUO                      # face da placa-suporte do e-ink
    placa = box((p.EINK_PLACA_E, p.CX_L - 2 * p.CX_E + 1, p.CX_A - 2 * p.CX_E + 1), c=(xq1 - p.EINK_PLACA_E / 2, 0, 0))
    m = U(casca, pinos, placa)
    cortes = [cyl(p.M3_PILOTO / 2, 14, c=(XP - 7, y, z), axis="x", n=24) for y, z in PINOS]
    cortes += [cyl(p.M3_FURO / 2, 2 * p.CX_E + 2, c=(XF + p.CX_E / 2, y, z), axis="x", n=24) for y, z in p.PAD_FUROS]
    for sy in (-1, 1):   # cunha solar (topo) e alojamento LED (base)
        cortes.append(cyl(p.M3_FURO / 2, 2 * p.CX_E + 2, c=(XF + p.SOL_BOSS_X, sy * p.SOL_BOSS_Y, Z_CX), n=24))
        cortes.append(cyl(p.M3_FURO / 2, 2 * p.CX_E + 2, c=(XC, sy * LED_PORCA_Y, -Z_CX), n=24))
    xm = xq1 - p.EINK_PLACA_E / 2
    cortes.append(box((p.EINK_REB + 1, p.EINK_PCB_L + 2 * p.FOLGA, p.EINK_PCB_A + 2 * p.FOLGA), c=(xq1 - p.EINK_REB / 2 + 0.5, 0, 0)))  # rebaixo do e-ink
    cortes.append(box((p.EINK_PLACA_E + 2, p.EINK_JANELA[0], p.EINK_JANELA[1]), c=(xm, 0, 0)))                                       # janela passante
    cortes.append(box((p.EINK_PLACA_E + 2, p.CABO_FLAT[0], p.CABO_FLAT[1]), c=(xm, 0, -(p.EINK_PCB_A / 2 + p.FOLGA + 1 - p.CABO_FLAT[1] / 2 + 0.0))))  # cabo flat
    cortes.append(cyl(5, 2 * p.CX_E + 2, c=(XC, 0, Z_CX), n=24))      # passa-cabo do painel solar
    cortes.append(cyl(5, 2 * p.CX_E + 2, c=(XC, 0, -Z_CX), n=24))     # passa-cabo LED/PIR
    ys = p.ESP_LADO * p.CX_L / 2
    for dx, dz in p.ESP_FUROS:
        cortes.append(cyl(p.M3_FURO / 2, 2 * p.CX_E + 2, c=(XF + dx, ys, dz), axis="y", n=24))
    return D(m, *cortes)


def painel_frontal():
    """Chapa a laser (3 mm) que simula a tela; fica entre caixa e moldura. So volume para montagem/render."""
    return box((p.LASER_E, p.CX_L, p.CX_A), c=(XP + p.LASER_E / 2, 0, 0))


def moldura():
    """Moldura frontal da tela: janela = area visivel do e-ink; 4 furos passantes nos pinos."""
    x0 = XP + p.LASER_E
    m = box((p.MOLD_E, p.CX_L, p.CX_A), c=(x0 + p.MOLD_E / 2, 0, 0))
    cortes = [box((p.MOLD_E + 2, p.EINK_VIS_L, p.EINK_VIS_A), c=(x0 + p.MOLD_E / 2, 0, 0))]
    cortes += [cyl(p.M3_FURO / 2, p.MOLD_E + 2, c=(x0 + p.MOLD_E / 2, y, z), axis="x", n=24) for y, z in PINOS]
    return D(m, *cortes)


def alojamento_led_pir():
    """Copo sob a caixa: dome do PIR e LED no fundo; aba com 2 furos M3 para a base da caixa."""
    zt = -Z_CX                       # topo (encosta na base da caixa)
    zb = zt - p.LED_A
    corpo = box((p.LED_P, p.LED_L, p.LED_A), c=(XC, 0, (zt + zb) / 2))
    aba = box((p.LED_P, p.LED_L + 2 * p.LED_ABA, p.LED_FLANGE_E), c=(XC, 0, zt - p.LED_FLANGE_E / 2))
    m = U(corpo, aba)
    cav = box((p.LED_P - 2 * p.LED_PAREDE, p.LED_L - 2 * p.LED_PAREDE, p.LED_A - p.LED_PAREDE + 1),
              c=(XC, 0, zt + 1 - (p.LED_A - p.LED_PAREDE + 1) / 2))
    cortes = [cav, cyl(p.PIR_D / 2, p.LED_PAREDE + 2, c=(XC, p.PIR_Y, zb + 1), n=48),
              cyl(p.LED_D / 2, p.LED_PAREDE + 2, c=(XC, p.LED_Y, zb + 1), n=24)]
    cortes += [cyl(p.M3_FURO / 2, p.LED_FLANGE_E + 2, c=(XC, s * LED_PORCA_Y, zt - p.LED_FLANGE_E / 2), n=24) for s in (-1, 1)]
    return D(m, *cortes)
