"""Pecas 2D para corte/gravacao a laser -> DXF + SVG (exportacao leve: laser_io.py).
Convencao: CORTE = vermelho (DXF cor 1, SVG stroke #ff0000); GRAVACAO = preto (DXF cor 7, SVG fill #000000).
Tela/placa so com o essencial (ponto, 2 linhas com minutos, icone): menos vertices = laser mais rapido."""
from shapely.ops import unary_union

import parametros as p
from laser_io import CORTE, GRAV, ajustar_chapa, circ, furo, poly, retang, rr, salvar, texto

LINHAS = (("875A-10", "4 min"), ("875P-10", "12 min"))


def onibus(x, y, w, tol=0.1):
    """Icone de onibus (canto inferior esquerdo x,y; largura w): corpo vazado + 2 rodas (CIRCLE). Devolve itens GRAV."""
    h = 0.62 * w
    r = 0.07 * h
    corpo = retang(x, y + 0.16 * h, w, 0.84 * h, r * 2)
    janelas = [retang(x + w * (0.07 + 0.2 * i), y + 0.52 * h, w * 0.16, 0.26 * h) for i in range(4)]
    para_brisa = retang(x + w * 0.88, y + 0.52 * h, w * 0.08, 0.26 * h)
    cava = [furo(x + w * f, y + 0.16 * h, 0.40 * h) for f in (0.24, 0.76)]
    g = corpo.difference(unary_union([*janelas, para_brisa, *cava]))
    return [poly(GRAV, g, tol)] + [circ(GRAV, x + w * f, y + 0.16 * h, 0.28 * h) for f in (0.24, 0.76)]


def _moldura(x, y, w, h, e):
    return poly(GRAV, retang(x, y, w, h).difference(retang(x + e, y + e, w - 2 * e, h - 2 * e)))


def painel_frontal():
    """Chapa 3 mm que simula o e-ink: tela gravada na area visivel."""
    W, H = p.CX_L, p.CX_A
    it = [rr(CORTE, 0, 0, W, H, 3)]
    it += [circ(CORTE, W / 2 + sy * p.PINO_DY, H / 2 + sz * p.PINO_DZ, p.M3_FURO) for sy in (-1, 1) for sz in (-1, 1)]
    sw, sh = p.EINK_VIS_L, p.EINK_VIS_A
    sx, sy = (W - sw) / 2, (H - sh) / 2
    top = sy + sh
    it.append(_moldura(sx + 0.6, sy + 0.6, sw - 1.2, sh - 1.2, 0.8))
    it += onibus(sx + 6, top - 15, 17)
    it.append(poly(GRAV, texto("PONTO 12345", sx + 28, top - 12, 7.5, negrito=True)))
    it.append(poly(GRAV, retang(sx + 6, top - 19, sw - 12, 0.6)))
    for i, (linha, tempo) in enumerate(LINHAS):
        b = top - 38 - 34 * i
        it.append(poly(GRAV, texto(linha, sx + 6, b, 11, negrito=True)))
        it.append(poly(GRAV, texto(tempo, sx + sw - 6, b, 15, "r", negrito=True)))
        if i == 0:
            it.append(poly(GRAV, retang(sx + 6, b - 9, sw - 12, 0.4)))
    return it


def placa_parada():
    """Placa de parada redesenhada (hierarquia: ponto > linha > tempo)."""
    W, H = p.PLACA_L, p.PLACA_A
    T = 0.25   # texto grande (20-30 mm): tolerancia maior sem perder leitura
    it = [rr(CORTE, 0, 0, W, H, 0.04 * W)]
    for yy in (p.FITA_RECUO, H - p.FITA_RECUO):
        it += [circ(CORTE, W / 2 + dx, yy, 5.5) for dx in (-p.CALCO_Y / 3, p.CALCO_Y / 3)]
    m = 0.04 * W
    it.append(_moldura(m, m, W - 2 * m, H - 2 * m, 1.2))
    faixa = retang(0.08 * W, 0.80 * H, 0.84 * W, 0.12 * H, 0.015 * W)
    it.append(poly(GRAV, faixa.difference(texto("PARADA", W / 2, 0.835 * H, 0.07 * H, "c", True)), T))
    it.append(poly(GRAV, texto("PONTO 12345", 0.08 * W, 0.70 * H, 0.055 * H, negrito=True), T))
    it += onibus(0.62 * W, 0.62 * H, 0.30 * W, T)
    it.append(poly(GRAV, retang(0.08 * W, 0.595 * H, 0.84 * W, 0.004 * H)))
    for i, (linha, tempo) in enumerate(LINHAS):
        b = 0.50 * H - 0.18 * H * i
        it.append(poly(GRAV, texto(linha, 0.08 * W, b, 0.055 * H, negrito=True), T))
        it.append(poly(GRAV, texto(tempo, 0.92 * W, b, 0.07 * H, "r", True), T))
    return it


def tampa_eletronica():
    """Tampa da caixa de eletronica (unidade superior): 4 furos M3 nos pinos. Producao: policarbonato."""
    W, H = p.EL_L, p.EL_A
    return [rr(CORTE, 0, 0, W, H, 3)] + [circ(CORTE, W / 2 + sy * p.EL_PINO_DY, H / 2 + sz * p.EL_PINO_DZ, p.M3_FURO) for sy in (-1, 1) for sz in (-1, 1)]


def espelho_disco():
    return [circ(CORTE, 0, 0, p.ESP_D), circ(GRAV, 0, 0, p.ESP_D * 0.12)]


PECAS = (("painel_frontal_tela", painel_frontal), ("tampa_eletronica", tampa_eletronica),
         ("placa_parada_redesenhada", placa_parada), ("espelho_disco", espelho_disco))


def gerar_laser(pasta):
    return {n: salvar(n, f(), pasta) for n, f in PECAS}


def pecas_itens():
    """Itens ja ajustados a chapa (origem em 0,0): nome -> (itens, w, h). Usado na prancha de fabricacao."""
    out = {}
    for n, f in PECAS:
        it, w, h, _, _ = ajustar_chapa(f())
        out[n] = (it, w, h)
    return out
