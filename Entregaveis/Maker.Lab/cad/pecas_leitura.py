"""UNIDADE DE LEITURA (centro da tela a Z_TELA_C): caixa do display e-ink reforcada, painel frontal (laser) e moldura.
Presa na chapa_traseira do sanduiche (chapas.py), face TRASEIRA do totem (montagem gira 180 graus). Coordenadas locais: z=0 no meio da caixa."""
import numpy as np
import trimesh
import parametros as p
from geom import U, D, box, cyl, furo_escareado

XF = p.XF_LEIT                      # face de tras da caixa = face de fora da chapa traseira
XC = XF + p.CX_P / 2                # centro da caixa em X
XP = XF + p.CX_P                    # face frontal da caixa (rebordo)
PINOS = [(sy * p.PINO_DY, sz * p.PINO_DZ) for sy in (-1, 1) for sz in (-1, 1)]
Z_CX = p.CX_A / 2


def caixa_display():
    """Casca aberta na frente (+X); pinos de parafuso nos cantos; placa-suporte do e-ink; prensa-cabo lateral +Y."""
    ext = box((p.CX_P, p.CX_L, p.CX_A), c=(XC, 0, 0))
    interior = box((p.CX_P, p.CX_L - 2 * p.CX_E, p.CX_A - 2 * p.CX_E), c=(XC + p.CX_E, 0, 0))
    casca = D(ext, interior)
    pinos = U(*[cyl(p.PINO_R, p.CX_P - p.CX_E, c=(XC + p.CX_E / 2, y, z), axis="x", n=24) for y, z in PINOS])
    xq1 = XP - p.EINK_RECUO                      # face da placa-suporte do e-ink
    placa = box((p.EINK_PLACA_E, p.CX_L - 2 * p.CX_E + 1, p.CX_A - 2 * p.CX_E + 1), c=(xq1 - p.EINK_PLACA_E / 2, 0, 0))
    m = U(casca, pinos, placa)
    cortes = [cyl(p.M3_PILOTO / 2, 14, c=(XP - 7, y, z), axis="x", n=16) for y, z in PINOS]
    cortes += [cyl(p.M3_FURO / 2, 2 * p.CX_E + 2, c=(XF + p.CX_E / 2, y, z), axis="x", n=16) for y, z in p.PAD_FUROS]
    xm = xq1 - p.EINK_PLACA_E / 2
    cortes.append(box((p.EINK_REB + 1, p.EINK_PCB_L + 2 * p.FOLGA, p.EINK_PCB_A + 2 * p.FOLGA), c=(xq1 - p.EINK_REB / 2 + 0.5, 0, 0)))  # rebaixo do e-ink
    cortes.append(box((p.EINK_PLACA_E + 2, p.EINK_JANELA[0], p.EINK_JANELA[1]), c=(xm, 0, 0)))                                       # janela passante
    cortes.append(box((p.EINK_PLACA_E + 2, p.CABO_FLAT[0], p.CABO_FLAT[1]), c=(xm, 0, -(p.EINK_PCB_A / 2 + p.FOLGA + 1 - p.CABO_FLAT[1] / 2))))  # cabo flat
    cortes.append(cyl(p.PRENSA_D / 2, p.CX_E + 2, c=(XF + 22, p.CX_L / 2 - p.CX_E / 2, 30), axis="y", n=24))   # entrada do cabo do eletroduto
    return D(m, *cortes)


def painel_frontal():
    """Chapa a laser (3 mm) que simula a tela; 4 furos M3 nos mesmos pinos da moldura. Fica atras do piso da moldura."""
    m = box((p.LASER_E, p.CX_L, p.CX_A), c=(XP + p.LASER_E / 2, 0, 0))
    return D(m, *[cyl(p.M3_FURO / 2, p.LASER_E + 2, c=(XP + p.LASER_E / 2, y, z), axis="x", n=24) for y, z in PINOS])


def _hull(x0, x1, w, h, x2, w2, h2):
    """Casco convexo: retangulo w x h em x0 e x1, depois w2 x h2 em x2 (borda frontal chanfrada)."""
    pts = [(x, sy * ww / 2, sz * hh / 2) for x, ww, hh in ((x0, w, h), (x1, w, h), (x2, w2, h2)) for sy in (-1, 1) for sz in (-1, 1)]
    return trimesh.convex.convex_hull(np.array(pts))


def moldura():
    """Bandeja da tela: piso frontal com janela (area visivel do e-ink) + aro por tras que segura o painel de 3 mm
    (rebaixo = painel + folga em volta, profundidade painel + folga + labio sobre a caixa). Furos nos pinos com escareado 90 graus (cabeca M3 escareada rente). Piso aliviado (recortes fora da janela) para imprimir rapido."""
    rw, rh = p.CX_L + 2 * p.FOLGA, p.CX_A + 2 * p.FOLGA            # rebaixo
    wo, ho = rw + 2 * p.MOLD_BORDA, rh + 2 * p.MOLD_BORDA
    xb = XP - p.MOLD_LABIO                                          # tras do aro
    xf = XP + p.LASER_E + p.FOLGA                                   # tras do piso
    xt = xf + p.MOLD_E                                              # frente
    m = _hull(xb, xt - p.MOLD_CH, wo, ho, xt, wo - 2 * p.MOLD_CH, ho - 2 * p.MOLD_CH)
    cortes = [box((xf - xb + 1, rw, rh), c=((xb + xf) / 2 - 0.5, 0, 0)),
              box((p.MOLD_E + 2, p.EINK_VIS_L, p.EINK_VIS_A), c=((xf + xt) / 2, 0, 0))]
    mb, mj, rp = p.MOLD_ALIVIO                                       # alivio do piso: so fica aro, moldura da janela e ilhas dos furos
    xm = (xf + xt) / 2
    fy, fz = p.EINK_VIS_L / 2 + mj, p.EINK_VIS_A / 2 + mj           # meio-lado do bloco em volta da janela
    pontes = [box((p.MOLD_E + 4, 9.0, p.PINO_DZ - fz + 1), c=(xm, sy * (fy - 1.5), sz * (p.PINO_DZ + fz - 1) / 2))
              for sy in (-1, 1) for sz in (-1, 1)]                  # pontes bloco da janela -> ilha do furo -> aro (sem elas o bloco sai solto)
    alivio = D(box((p.MOLD_E + 2, rw - 2 * mb, rh - 2 * mb), c=(xm, 0, 0)),
               box((p.MOLD_E + 4, 2 * fy, 2 * fz), c=(xm, 0, 0)),
               *[cyl(rp, p.MOLD_E + 4, c=(xm, y, z), axis="x", n=32) for y, z in PINOS], *pontes)
    cortes.append(alivio)
    for y, z in PINOS:
        cortes.append(furo_escareado(p.M3_FURO / 2, p.M3_ESC_D / 2, (xt, y, z)))   # furo M3 + escareado 90 graus: cabeca M3 rente com a frente
    return D(m, *cortes)
