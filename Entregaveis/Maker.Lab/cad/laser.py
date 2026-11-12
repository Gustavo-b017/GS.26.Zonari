"""Pecas 2D para corte/gravacao a laser -> DXF + SVG.
Convencao: CORTE = vermelho (DXF cor 1, SVG stroke #ff0000); GRAVACAO = preto (DXF cor 7, SVG fill #000000)."""
from pathlib import Path
import ezdxf
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import parametros as p

CORTE, GRAV = "CORTE", "GRAVACAO"


def retang(x, y, w, h, r=0.0):
    if r <= 0:
        return box(x, y, x + w, y + h)
    return box(x + r, y + r, x + w - r, y + h - r).buffer(r, quad_segs=24)


def furo(x, y, d):
    return Point(x, y).buffer(d / 2, quad_segs=32)


def texto(s, x, y, size, anc="l", negrito=False):
    """Texto como poligonos (sem depender de fonte no software do laser). y = linha de base; size = altura do em (mm)."""
    fp = FontProperties(family="DejaVu Sans", weight="bold" if negrito else "normal")
    g = None
    for r in TextPath((0, 0), s, size=size, prop=fp).to_polygons():
        if len(r) >= 3:
            pg = Polygon(r).buffer(0)
            g = pg if g is None else g.symmetric_difference(pg)
    x0, _, x1, _ = g.bounds
    dx = {"l": x - x0, "r": x - x1, "c": x - (x0 + x1) / 2}[anc]
    return affinity.translate(g, dx, y)


def onibus(x, y, w):
    """Icone de onibus (canto inferior esquerdo x,y; largura w)."""
    h = 0.62 * w
    r = 0.07 * h
    corpo = retang(x, y + 0.16 * h, w, 0.84 * h, r * 2)
    janelas = [retang(x + w * (0.07 + 0.2 * i), y + 0.52 * h, w * 0.16, 0.26 * h, r * 0.5) for i in range(4)]
    para_brisa = retang(x + w * 0.88, y + 0.52 * h, w * 0.08, 0.26 * h, r * 0.5)
    faixa = retang(x + w * 0.04, y + 0.34 * h, w * 0.92, 0.05 * h)
    rodas = [furo(x + w * f, y + 0.16 * h, 0.28 * h) for f in (0.24, 0.76)]
    cava = [furo(x + w * f, y + 0.16 * h, 0.40 * h) for f in (0.24, 0.76)]
    g = corpo.difference(unary_union([*janelas, para_brisa, faixa, *cava]))
    return g.union(unary_union(rodas))


def painel_frontal():
    """Chapa 3 mm que simula o e-ink: tela gravada na area visivel."""
    W, H = p.CX_L, p.CX_A
    it = [(CORTE, retang(0, 0, W, H, 3))]
    it += [(CORTE, furo(W / 2 + sy * p.PINO_DY, H / 2 + sz * p.PINO_DZ, p.M3_FURO)) for sy in (-1, 1) for sz in (-1, 1)]
    sw, sh = p.EINK_VIS_L, p.EINK_VIS_A
    sx, sy = (W - sw) / 2, (H - sh) / 2
    top = sy + sh
    it.append((GRAV, retang(sx + 0.6, sy + 0.6, sw - 1.2, sh - 1.2).difference(retang(sx + 1.4, sy + 1.4, sw - 2.8, sh - 2.8))))
    it.append((GRAV, onibus(sx + 6, top - 15, 17)))
    it.append((GRAV, texto("PONTO 12345", sx + 28, top - 12, 7.5, negrito=True)))
    it.append((GRAV, texto("Zonari", sx + sw - 6, top - 12, 6, "r")))
    it.append((GRAV, retang(sx + 6, top - 19, sw - 12, 0.6)))
    for i, (linha, dest, tempo) in enumerate((("875A-10", "Jd. Exemplo", "4 min"), ("875P-10", "Term. Exemplo", "12 min"))):
        b = top - 33 - 36 * i
        it.append((GRAV, texto(linha, sx + 6, b, 11, negrito=True)))
        it.append((GRAV, texto(dest, sx + 6, b - 8, 6)))
        it.append((GRAV, texto("chega em", sx + sw - 6, b + 8, 5.5, "r")))
        it.append((GRAV, texto(tempo, sx + sw - 6, b - 4, 15, "r", negrito=True)))
        if i == 0:
            it.append((GRAV, retang(sx + 6, b - 13, sw - 12, 0.4)))
    it.append((GRAV, texto("previsão simulada · protótipo", sx + sw / 2, sy + 4, 4.2, "c")))
    return it


def placa_parada():
    """Placa de parada redesenhada (hierarquia: ponto > linha > tempo)."""
    W, H = p.PLACA_L, p.PLACA_A
    it = [(CORTE, retang(0, 0, W, H, 0.04 * W))]
    for yy in (p.FITA_RECUO, H - p.FITA_RECUO):
        it += [(CORTE, furo(W / 2 + dx, yy, 5.5)) for dx in (-p.CALCO_Y / 3, p.CALCO_Y / 3)]
    m = 0.04 * W
    it.append((GRAV, retang(m, m, W - 2 * m, H - 2 * m).difference(retang(m + 1.2, m + 1.2, W - 2 * m - 2.4, H - 2 * m - 2.4))))
    faixa = retang(0.08 * W, 0.80 * H, 0.84 * W, 0.12 * H, 0.015 * W)
    it.append((GRAV, faixa.difference(texto("PARADA", W / 2, 0.835 * H, 0.07 * H, "c", True))))
    it.append((GRAV, texto("PONTO 12345", 0.08 * W, 0.70 * H, 0.055 * H, negrito=True)))
    it.append((GRAV, onibus(0.62 * W, 0.62 * H, 0.30 * W)))
    it.append((GRAV, retang(0.08 * W, 0.595 * H, 0.84 * W, 0.004 * H)))
    for i, (linha, dest, tempo) in enumerate((("875A-10", "Jd. Exemplo", "4 min"), ("875P-10", "Term. Exemplo", "12 min"))):
        b = 0.50 * H - 0.18 * H * i
        it.append((GRAV, texto(linha, 0.08 * W, b, 0.055 * H, negrito=True)))
        it.append((GRAV, texto(dest, 0.08 * W, b - 0.045 * H, 0.03 * H)))
        it.append((GRAV, texto("chega em", 0.92 * W, b + 0.045 * H, 0.026 * H, "r")))
        it.append((GRAV, texto(tempo, 0.92 * W, b - 0.01 * H, 0.07 * H, "r", True)))
    it.append((GRAV, texto("ZONARI · protótipo", W / 2, 0.075 * H, 0.025 * H, "c")))
    return it


def tampa_eletronica():
    """Tampa da caixa de eletronica (unidade superior): 4 furos M3 nos pinos. Producao: policarbonato."""
    W, H = p.EL_L, p.EL_A
    return [(CORTE, retang(0, 0, W, H, 3))] + [(CORTE, furo(W / 2 + sy * p.EL_PINO_DY, H / 2 + sz * p.EL_PINO_DZ, p.M3_FURO)) for sy in (-1, 1) for sz in (-1, 1)]


def espelho_disco():
    return [(CORTE, furo(0, 0, p.ESP_D)), (GRAV, furo(0, 0, p.ESP_D * 0.12))]


def ajustar_chapa(itens):
    """Move para origem; gira 90 graus se so couber assim; reduz escala se nao couber. Devolve (itens, w, h, escala, girou)."""
    todos = [g for _, g in itens]
    x0 = min(g.bounds[0] for g in todos)
    y0 = min(g.bounds[1] for g in todos)
    itens = [(l, affinity.translate(g, -x0, -y0)) for l, g in itens]
    w = max(g.bounds[2] for _, g in itens)
    h = max(g.bounds[3] for _, g in itens)
    cw, ch = p.CHAPA_MAX
    girou = False
    if (w > cw or h > ch) and h <= cw and w <= ch:
        itens = [(l, affinity.rotate(g, 90, origin=(0, 0))) for l, g in itens]
        itens = [(l, affinity.translate(g, h, 0)) for l, g in itens]
        w, h, girou = h, w, True
    esc = min(1.0, cw / w, ch / h)
    if esc < 1:
        itens = [(l, affinity.scale(g, esc, esc, origin=(0, 0))) for l, g in itens]
        w, h = w * esc, h * esc
    return itens, w, h, esc, girou


def _aneis(g):
    for pg in getattr(g, "geoms", [g]):
        if pg.is_empty or pg.geom_type != "Polygon":
            continue
        yield list(pg.exterior.coords)[:-1]
        for r in pg.interiors:
            yield list(r.coords)[:-1]


def salvar(nome, itens, pasta):
    """Grava pasta/nome.dxf e pasta/nome.svg. Retorna dict com tamanho (mm) e escala aplicada."""
    itens, w, h, esc, girou = ajustar_chapa(itens)
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    doc.layers.add(CORTE, color=1)
    doc.layers.add(GRAV, color=7)
    msp = doc.modelspace()
    cortes, grav = [], []
    for lay, g in itens:
        for a in _aneis(g):
            msp.add_lwpolyline(a, close=True, dxfattribs={"layer": lay})
        (cortes if lay == CORTE else grav).append(g)
    doc.saveas(Path(pasta) / f"{nome}.dxf")

    def d(gs):
        return " ".join("M" + " L".join(f"{x:.3f},{h - y:.3f}" for x, y in a) + " Z" for g in gs for a in _aneis(g))

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}mm" height="{h:.2f}mm" viewBox="0 0 {w:.3f} {h:.3f}">\n'
           f'<title>{nome}</title><desc>Unidades mm. Vermelho=CORTE, preto=GRAVACAO. Chapa {p.LASER_E} mm.</desc>\n'
           f'<g id="CORTE" fill="none" stroke="#ff0000" stroke-width="0.1"><path d="{d(cortes)}"/></g>\n'
           f'<g id="GRAVACAO" fill="#000000" fill-rule="evenodd" stroke="none"><path d="{d(grav)}"/></g>\n</svg>\n')
    (Path(pasta) / f"{nome}.svg").write_text(svg, encoding="utf-8")
    cm = unary_union(cortes)
    gr = unary_union(grav).buffer(0) if grav else None
    return {"w": w, "h": h, "escala": esc, "girou": girou, "corte_mm": cm.boundary.length if not cm.is_empty else 0.0,
            "grav_mm2": gr.area if gr is not None else 0.0}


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
