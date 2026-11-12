"""Abracadeira bipartida + calco de TPU. UM gerador para as DUAS unidades (leitura e superior): mesma peca, impressa 2x cada.
Coordenadas locais: origem no eixo do poste, z=0 no meio da unidade."""
import parametros as p
from geom import U, D, I, box, cyl

XF = p.X_FACE   # face plana frontal do bloco = face de tras da caixa da unidade


def abracadeira(lado):
    """lado=+1: metade da frente (com bloco plano); lado=-1: metade de tras (com sextavados p/ porca)."""
    ro, ri, h, g = p.COLAR_FURO_R + p.COLAR_E, p.COLAR_FURO_R, p.COLAR_ALT, p.COLAR_GAP / 2
    ext = ro + p.ORELHA_E + 60
    metade = box((ext, 2 * (ro + p.ORELHA_L) + 60, h + 10), c=(lado * (g + ext / 2), 0, 0))
    luva = I(cyl(ro, h, n=64), metade)
    parts = [luva]
    ye = ro - 3 + (p.ORELHA_L + 3) / 2
    for s in (-1, 1):
        parts.append(box((p.ORELHA_E, p.ORELHA_L + 3, h), c=(lado * (g + p.ORELHA_E / 2), s * ye, 0)))
    if lado > 0:
        parts.append(box((XF - g, p.PAD_L, h), c=((XF + g) / 2, 0, 0)))
    m = U(*parts)
    cortes = [cyl(ri, h + 4, n=64)]
    for s in (-1, 1):
        for z in (-30, 30):
            cortes.append(cyl(p.M5_FURO / 2, p.ORELHA_E + 2, c=(lado * (g + p.ORELHA_E / 2), s * ye, z), axis="x"))
            if lado < 0:   # bolso sextavado da porca na face de tras da orelha
                cortes.append(cyl(p.M5_PORCA_AF / 1.732 + p.FOLGA, 5, c=(-(g + p.ORELHA_E - 2), s * ye, z), axis="x", n=6))
    if lado > 0:
        for y, z in p.PAD_FUROS:
            cortes.append(cyl(p.M3_PILOTO / 2, 16, c=(XF - 7, y, z), axis="x", n=24))
    return D(m, *cortes)


def calco(lado):
    """Meia-casca de TPU/EPDM entre poste e luva: preenche a diferenca (0 a ~20 mm) e da o aperto."""
    ri = p.POSTE_R - p.CALCO_APERTO
    anel = D(cyl(p.CALCO_RE, p.CALCO_ALT, n=64), cyl(ri, p.CALCO_ALT + 2, n=64))
    return I(anel, box((p.CALCO_RE + 1, 2 * p.CALCO_RE + 2, p.CALCO_ALT + 2), c=(lado * (p.COLAR_GAP / 2 + (p.CALCO_RE + 1) / 2), 0, 0)))
