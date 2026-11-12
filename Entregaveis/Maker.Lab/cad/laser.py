"""Pecas 2D para corte/gravacao a laser -> DXF + SVG (exportacao leve: laser_io.py).
Convencao: CORTE = vermelho (DXF cor 1, SVG stroke #ff0000); GRAVACAO = preto (DXF cor 7, SVG fill #000000).
Tela so com o essencial (ponto, 2 linhas com minutos, icone): menos vertices = laser mais rapido."""
import chapas
import parametros as p
from laser_io import CORTE, GRAV, ajustar_chapa, circ, corte_poly, grav, rr, rrpath, salvar, texto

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


def _furos_barra(zs):
    """Furos M6 das barras: (x, z) no plano da chapa PLACA_W (x=PLACA_W/2 +- BARRA_Y)."""
    return [circ(CORTE, p.PLACA_W / 2 + s * p.BARRA_Y, z, p.M6_FURO) for s in (-1, 1) for z in zs]


def placa_rota():
    """Placa de rota (MDF 3 mm, chapa FRONTAL do sanduiche): icone, nome do ponto e linhas (parametros.PONTO_NOME / LINHAS_PONTO).
    Sem furar o totem: 4 furos M6 para as barras, FORA da secao maxima; fita/EVA 2 mm na face de dentro."""
    W, H = p.PLACA_W, p.PLACA_H
    it = [rr(CORTE, 0, 0, W, H, 6)] + _furos_barra([z - p.PLACA_Z0 for z in p.BARRA_Z_LEIT]) + [_moldura(24, 24, W - 48, H - 48, 1.2)]
    it += onibus(40, H - 62, 46)
    it.append(grav(texto("PARADA", 98, H - 48, 17, negrito=True)))
    nome = p.PONTO_NOME.replace(", ", ",|").split("|")
    for i, ln in enumerate(nome):
        it.append(grav(texto(ln, 40, H - 86 - 17 * i, 12.5, negrito=True)))
    it.append(grav(rrpath(40, H - 130, W - 80, 0.8)))
    it.append(grav(texto("LINHA", 40, H - 146, 7), texto("DESTINO", 104, H - 146, 7)))
    for i, (linha, destino) in enumerate(p.LINHAS_PONTO):
        b = H - 182 - 36 * i
        it.append(grav(texto(linha, 40, b, 14, negrito=True), texto(destino, 104, b, 10.5, negrito=True)))
        it.append(grav(rrpath(40, b - 12, W - 80, 0.4)))
    return it


def chapa_traseira():
    """Chapa TRASEIRA do sanduiche (mesmo contorno e furos das barras da placa_rota): carrega a caixa_display (4 M3, mesmo padrao dos pinos)."""
    W, H = p.PLACA_W, p.PLACA_H
    zc = p.Z_TELA_C - p.PLACA_Z0
    return [rr(CORTE, 0, 0, W, H, 6)] + _furos_barra([z - p.PLACA_Z0 for z in p.BARRA_Z_LEIT]) + [circ(CORTE, W / 2 + y, zc + z, p.M3_FURO) for y, z in p.PAD_FUROS]


def chapa_vertical_topo():
    """Chapa vertical curta do topo (2x: frente e tras), z VERT_Z0..TOTEM_A, com 2 linguetas que entram nos rasgos do chapeu_topo e 4 furos M6."""
    W, H, t = p.PLACA_W, p.VERT_H, p.CAP_E
    pts, x = [(0, 0), (W, 0)], W
    pts += [(W, H)]
    for y in sorted(chapas.TAB_Y, reverse=True):
        pts += [(W / 2 + y + chapas.TAB_W / 2, H), (W / 2 + y + chapas.TAB_W / 2, H + t), (W / 2 + y - chapas.TAB_W / 2, H + t), (W / 2 + y - chapas.TAB_W / 2, H)]
    pts += [(0, H)]
    return [corte_poly(pts)] + _furos_barra(chapas.BARRA_Z_VERT)


def chapeu_topo():
    """Chapeu horizontal (apoia no topo do totem): rasgos das linguetas, 4 M3 da caixa, 2 M3 do LED/PIR e furos de cabo. Plano: x = Y do totem, y = X do totem."""
    W, H = p.CAP_Y, p.CAP_X1 - p.CAP_X0
    it = [rr(CORTE, 0, 0, W, H, 3)]
    for sx in (-1, 1):
        for y in chapas.TAB_Y:
            xa = (chapas.SLOT_X[0] if sx > 0 else -chapas.SLOT_X[1])
            it.append(rr(CORTE, W / 2 + y - (chapas.TAB_W + 0.2) / 2, xa - p.CAP_X0, chapas.TAB_W + 0.2, chapas.SLOT_X[1] - chapas.SLOT_X[0]))
    it += [circ(CORTE, W / 2 + y, x - p.CAP_X0, d) for x, y, d in chapas.CAP_FUROS]
    return it


def tampa_eletronica():
    """Tampa da caixa de eletronica (unidade superior): 4 furos M3 nos pinos. Producao: policarbonato."""
    W, H = p.EL_L, p.EL_A
    return [rr(CORTE, 0, 0, W, H, 3)] + [circ(CORTE, W / 2 + sy * p.EL_PINO_DY, H / 2 + sz * p.EL_PINO_DZ, p.M3_FURO) for sy in (-1, 1) for sz in (-1, 1)]


def espelho_disco():
    return [circ(CORTE, 0, 0, p.ESP_D), circ(GRAV, 0, 0, p.ESP_D * 0.12)]


PECAS = (("painel_frontal_tela", painel_frontal), ("placa_rota", placa_rota), ("chapa_traseira", chapa_traseira), ("tampa_eletronica", tampa_eletronica),
         ("chapeu_topo", chapeu_topo), ("chapa_vertical_topo", chapa_vertical_topo), ("espelho_disco", espelho_disco))


def gerar_laser(pasta):
    return {n: salvar(n, f(), pasta) for n, f in PECAS}


def pecas_itens():
    """Itens ja ajustados a chapa (origem em 0,0): nome -> (itens, w, h). Usado na prancha de fabricacao."""
    out = {}
    for n, f in PECAS:
        it, w, h, _, _ = ajustar_chapa(f())
        out[n] = (it, w, h)
    return out
