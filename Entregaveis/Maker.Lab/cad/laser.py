"""Pecas 2D para corte/gravacao a laser -> DXF + SVG (exportacao leve: laser_io.py).
Convencao: CORTE = vermelho (DXF cor 1, SVG stroke #ff0000); GRAVACAO = preto (DXF cor 7, SVG fill #000000).
Tela/placa so com o essencial (ponto, 2 linhas com minutos, icone): menos vertices = laser mais rapido."""
import parametros as p
from laser_io import CORTE, GRAV, ajustar_chapa, circ, grav, rr, rrpath, salvar, texto

LINHAS = (("875A-10", "4 min"), ("875P-10", "12 min"))


def onibus(x, y, w):
    """Icone de onibus (canto inferior esquerdo x,y; largura w): carroceria e janelas = retangulos arredondados, rodas = CIRCLE."""
    h = 0.62 * w
    cam = [rrpath(x, y + 0.26 * h, w, 0.74 * h, 0.16 * h)]
    cam += [rrpath(x + w * (0.07 + 0.22 * i), y + 0.56 * h, w * 0.18, 0.28 * h, 0.05 * h) for i in range(3)]
    cam.append(rrpath(x + w * 0.76, y + 0.56 * h, w * 0.17, 0.28 * h, 0.05 * h))
    return [grav(*cam)] + [circ(GRAV, x + w * f, y + 0.11 * h, 0.22 * h) for f in (0.24, 0.76)]


def _moldura(x, y, w, h, e):
    return grav(rrpath(x, y, w, h), rrpath(x + e, y + e, w - 2 * e, h - 2 * e))


def furos_painel():
    """Centros (x, y) dos 4 furos M3 no painel (origem = canto inferior esquerdo); mesmos pinos da moldura."""
    return [(p.CX_L / 2 + sy * p.PINO_DY, p.CX_A / 2 + sz * p.PINO_DZ) for sy in (-1, 1) for sz in (-1, 1)]


def painel_frontal():
    """Chapa 3 mm que simula o e-ink: tela gravada na area visivel."""
    W, H = p.CX_L, p.CX_A
    it = [rr(CORTE, 0, 0, W, H, 3)]
    it += [circ(CORTE, x, y, p.M3_FURO) for x, y in furos_painel()]
    sw, sh = p.EINK_VIS_L, p.EINK_VIS_A
    sx, sy = (W - sw) / 2, (H - sh) / 2
    top = sy + sh
    it.append(_moldura(sx + 0.6, sy + 0.6, sw - 1.2, sh - 1.2, 0.8))
    it += onibus(sx + 6, top - 15, 17)
    it.append(grav(texto("PONTO 12345", sx + 28, top - 12, 7.5, negrito=True)))
    it.append(grav(rrpath(sx + 6, top - 19, sw - 12, 0.6)))
    for i, (linha, tempo) in enumerate(LINHAS):
        b = top - 38 - 34 * i
        it.append(grav(texto(linha, sx + 6, b, 11, negrito=True)))
        it.append(grav(texto(tempo, sx + sw - 6, b, 15, "r", negrito=True)))
        if i == 0:
            it.append(grav(rrpath(sx + 6, b - 9, sw - 12, 0.4)))
    return it


def placa_parada():
    """Placa de parada redesenhada (hierarquia: ponto > linha > tempo)."""
    W, H = p.PLACA_L, p.PLACA_A
    T = 0.1   # texto grande (20-30 mm): tolerancia maior, mesmo aspecto liso
    it = [rr(CORTE, 0, 0, W, H, 0.04 * W)]
    for yy in (p.FITA_RECUO, H - p.FITA_RECUO):
        it += [circ(CORTE, W / 2 + dx, yy, 5.5) for dx in (-p.CALCO_Y / 3, p.CALCO_Y / 3)]
    m = 0.04 * W
    it.append(_moldura(m, m, W - 2 * m, H - 2 * m, 1.2))
    yf = H - p.FITA_RECUO + 5.5 + 8.0   # faixa do titulo acima dos furos de corte da fita (borda do furo + 8 mm)
    it.append(grav(rrpath(0.08 * W, yf, 0.84 * W, 0.075 * H, 0.015 * W), texto("PARADA", W / 2, yf + 4.8, 0.07 * H, "c", True), tol=T))
    it.append(grav(texto("PONTO 12345", 0.08 * W, 0.70 * H, 0.055 * H, negrito=True), tol=T))
    it += onibus(0.69 * W, 0.62 * H, 0.23 * W)
    it.append(grav(rrpath(0.08 * W, 0.595 * H, 0.84 * W, 0.004 * H)))
    for i, (linha, tempo) in enumerate(LINHAS):
        b = 0.50 * H - 0.18 * H * i
        it.append(grav(texto(linha, 0.08 * W, b, 0.055 * H, negrito=True), tol=T))
        it.append(grav(texto(tempo, 0.92 * W, b, 0.07 * H, "r", True), tol=T))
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
