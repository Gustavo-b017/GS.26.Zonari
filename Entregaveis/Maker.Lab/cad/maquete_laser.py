"""MAQUETE 1:10 (laser): chapas de CHAPA_MAQUETE_E mm (mm da maquete). placa_rota (gravada), chapa_traseira, chapeu_topo, chapa_vertical_topo (2x) e teste de encaixe.
Gravacao com tolerancia de curva fina (0,01 mm): o texto e pequeno. Rasgos/linguetas derivam da espessura da chapa."""
import maquete3d as m3
import parametros as p
from laser import onibus
from laser_io import CORTE, GRAV, circ, corte_poly, grav, rr, rrpath, texto

S, E = p.ESCALA_MAQUETE, p.CHAPA_MAQUETE_E
W, H = p.MAQ_PLACA_W, p.PLACA_H * S
BY = p.BARRA_Y * S                                   # furos dos pinos a +-14 mm do eixo
FURO = p.FURO_PINO_M
TOL = 0.01
TAB_W = m3.TAB_W * S
TEXTO_EM = p.MAQ_TEXTO_MIN                           # altura do texto (em): minimo legivel; o real escalado (1,05 a 1,4) ficaria menor
MARG = 3.8                                           # moldura da placa: >= 1 mm do contorno dos furos


def _g(*paths):
    return grav(*paths, tol=TOL)


def _largura(s, em, negrito=False):
    return texto(s, 0, 0, em, negrito=negrito).get_extents().width


def _quebrar(s, em, maxw):
    """Quebra o texto em linhas (por palavra) que cabem em maxw."""
    linhas, atual = [], ""
    for w in s.split():
        t = (atual + " " + w).strip()
        if _largura(t, em) <= maxw or not atual:
            atual = t
        else:
            linhas.append(atual)
            atual = w
    return linhas + [atual]


def _furos(zs):
    return [circ(CORTE, W / 2 + s * BY, z, FURO) for s in (-1, 1) for z in zs]


def zs_leit():
    return [(z - m3.PLACA_Z[0]) * S for z in m3.BARRA_Z_L]


def placa_rota():
    """Placa de rota 32 x 40 mm: icone, PARADA, nome do ponto (em quebra de linha) e linhas (numero em negrito + destino, empilhados). Texto >= MAQ_TEXTO_MIN."""
    it = [rr(CORTE, 0, 0, W, H, 0.6)] + _furos(zs_leit())
    xi, wi = MARG + 1.3, W - 2 * MARG - 2.6                     # area util do texto (1,3 mm da moldura)
    it.append(_g(rrpath(MARG, MARG, W - 2 * MARG, H - 2 * MARG), rrpath(MARG + 0.3, MARG + 0.3, W - 2 * MARG - 0.6, H - 2 * MARG - 0.6)))
    y = H - MARG - 0.3 - 1.0
    it += onibus(xi, y - 4.2, 7.0)
    it.append(_g(texto("PARADA", xi + 8.6, y - 2.9, 2.4, negrito=True)))
    y -= 7.4
    for ln in _quebrar(p.PONTO_NOME, TEXTO_EM, wi):
        it.append(_g(texto(ln, xi, y, TEXTO_EM)))
        y -= TEXTO_EM + 0.4
    y += 0.4 - 0.5
    it.append(_g(rrpath(xi, y, wi, 0.2)))
    y -= 2.2
    for linha, destino in p.LINHAS_PONTO:
        it.append(_g(texto(linha, xi, y, 1.8, negrito=True)))
        it.append(_g(texto(destino, xi, y - 1.9, TEXTO_EM)))
        y -= 4.5
    return it


def chapa_traseira():
    """Chapa traseira (mesmo contorno e furos): guia gravada da posicao da caixa do display (20 x 14 mm) para a colagem."""
    zc = (m3.Z_TELA - m3.PLACA_Z[0]) * S
    cx, cy = p.CX_L * S, p.CX_A * S
    return [rr(CORTE, 0, 0, W, H, 0.6)] + _furos(zs_leit()) + [_g(rrpath(W / 2 - cx / 2, zc - cy / 2, cx, cy), rrpath(W / 2 - cx / 2 + 0.3, zc - cy / 2 + 0.3, cx - 0.6, cy - 0.6))]


def chapa_vertical_topo():
    """Chapa vertical do topo (2x), com 2 linguetas de E x E que entram nos rasgos do chapeu e 4 furos de pino."""
    h = p.VERT_H * S
    pts = [(0, 0), (W, 0), (W, h)]
    for y in sorted(m3.TAB_Y, reverse=True):
        c = W / 2 + y * S
        pts += [(c + TAB_W / 2, h), (c + TAB_W / 2, h + E), (c - TAB_W / 2, h + E), (c - TAB_W / 2, h)]
    pts += [(0, h)]
    return [corte_poly(pts)] + _furos([(z - m3.VERT_Z[0]) * S for z in m3.BARRA_Z_S])


def _rasgo(xc, y0, w, h):
    return rr(CORTE, xc - w / 2, y0, w, h)


def chapeu_topo():
    """Chapeu horizontal 27 x 18,5 mm: 4 rasgos (largura da lingueta + 0,2; comprimento cobre P de 60 a 80 (TOTEM_P_MIN/MAX))."""
    cw, ch = p.CAP_Y * S, (p.CAP_X1 - m3.CAP_X0) * S
    it = [rr(CORTE, 0, 0, cw, ch, 0.3)]
    sl = (m3.SLOT_X[1] - m3.SLOT_X[0]) * S
    for sx in (-1, 1):
        xa = (m3.SLOT_X[0] if sx > 0 else -m3.SLOT_X[1])
        for y in m3.TAB_Y:
            it.append(_rasgo(cw / 2 + y * S, (xa - m3.CAP_X0) * S, TAB_W + 0.2, sl))
    return it


def teste_encaixe():
    """Teste minusculo: 1 rasgo (lingueta + 0,2 x comprimento do rasgo do chapeu) numa tira e 1 lingueta com 1 furo de pino (a 2 mm da borda, como nas chapas)."""
    sl = (m3.SLOT_X[1] - m3.SLOT_X[0]) * S
    a = [rr(CORTE, 0, 0, 10.0, sl + 4.0, 0.3), rr(CORTE, 5.0 - (TAB_W + 0.2) / 2, 2.0, TAB_W + 0.2, sl)]
    x0, h = 13.0, 6.0
    pts = [(x0, 0), (x0 + 10.0, 0), (x0 + 10.0, h), (x0 + 5.0 + TAB_W / 2, h), (x0 + 5.0 + TAB_W / 2, h + E), (x0 + 5.0 - TAB_W / 2, h + E), (x0 + 5.0 - TAB_W / 2, h), (x0, h)]
    return a + [corte_poly(pts), circ(CORTE, x0 + 2.0, 2.5, FURO)]


PECAS = (("placa_rota_maq", placa_rota), ("chapa_traseira_maq", chapa_traseira), ("chapeu_topo_maq", chapeu_topo),
         ("chapa_vertical_topo_maq", chapa_vertical_topo), ("teste_encaixe_maq", teste_encaixe))
