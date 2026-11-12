"""Itens 2D de laser e exportacao DXF/SVG leves. Item = (camada, geometria shapely, nativo).
nativo: ("c", x, y, r) circulo | ("rr", x, y, w, h, r) retangulo (r>0 = cantos em arco) | None = poligono (texto/icone).
CORTE (vermelho, DXF cor 1) = so nativos: CIRCLE e LWPOLYLINE (arcos por bulge). GRAVACAO (preto, cor 7) = areas fechadas
unidas (sem sobreposicao), simplificadas, sem segmento < MIN_SEG; circulos de gravacao seguem nativos."""
import math
from pathlib import Path

import ezdxf
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import parametros as p

CORTE, GRAV = "CORTE", "GRAVACAO"
TOL = 0.1        # mm, tolerancia da simplificacao de texto/icone
MIN_SEG = 0.05   # mm, menor segmento admitido na gravacao
BULGE = math.tan(math.pi / 8)   # arco de 90 graus


def retang(x, y, w, h, r=0.0):
    if r <= 0:
        return box(x, y, x + w, y + h)
    return box(x + r, y + r, x + w - r, y + h - r).buffer(r, quad_segs=24)


def furo(x, y, d):
    return Point(x, y).buffer(d / 2, quad_segs=32)


def rr(lay, x, y, w, h, r=0.0):
    return (lay, retang(x, y, w, h, r), ("rr", x, y, w, h, r))


def circ(lay, x, y, d):
    return (lay, furo(x, y, d), ("c", x, y, d / 2))


def poly(lay, g, tol=TOL):
    return (lay, g.simplify(tol, preserve_topology=True), None)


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


def mover(itens, M):
    """Aplica a matriz afim [a,b,d,e,xo,yo] (so rotacao de 90 graus + escala uniforme + translacao) a geometria e nativos."""
    a, b, d, e, xo, yo = M
    s = math.sqrt(abs(a * e - b * d))
    pt = lambda x, y: (a * x + b * y + xo, d * x + e * y + yo)
    out = []
    for lay, g, nat in itens:
        g = affinity.affine_transform(g, M)
        if nat and nat[0] == "c":
            nat = ("c", *pt(nat[1], nat[2]), nat[3] * s)
        elif nat:
            (x0, y0), (x1, y1) = pt(nat[1], nat[2]), pt(nat[1] + nat[3], nat[2] + nat[4])
            nat = ("rr", min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0), nat[5] * s)
        out.append((lay, g, nat))
    return out


def ajustar_chapa(itens):
    """Move para origem; gira 90 graus se so couber assim; reduz escala se nao couber. Devolve (itens, w, h, escala, girou)."""
    x0 = min(g.bounds[0] for _, g, _ in itens)
    y0 = min(g.bounds[1] for _, g, _ in itens)
    itens = mover(itens, [1, 0, 0, 1, -x0, -y0])
    w, h = max(g.bounds[2] for _, g, _ in itens), max(g.bounds[3] for _, g, _ in itens)
    cw, ch = p.CHAPA_MAX
    girou = False
    if (w > cw or h > ch) and h <= cw and w <= ch:
        itens, w, h, girou = mover(itens, [0, -1, 1, 0, h, 0]), h, w, True
    esc = min(1.0, cw / w, ch / h)
    if esc < 1:
        itens, w, h = mover(itens, [esc, 0, 0, esc, 0, 0]), w * esc, h * esc
    return itens, w, h, esc, girou


def _limpo(coords):
    """Anel sem vertices a menos de MIN_SEG do anterior (e sem repetir o fechamento)."""
    pts = [coords[0]]
    for q in coords[1:]:
        if math.dist(q, pts[-1]) >= MIN_SEG:
            pts.append(q)
    while len(pts) > 1 and math.dist(pts[0], pts[-1]) < MIN_SEG:
        pts.pop()
    return pts


def _aneis(g):
    for pg in getattr(g, "geoms", [g]):
        if pg.is_empty or pg.geom_type != "Polygon":
            continue
        for r in (pg.exterior, *pg.interiors):
            a = _limpo(list(r.coords)[:-1])
            if len(a) >= 3:
                yield a


def _rr_pts(x, y, w, h, r):
    if r <= 0:
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], "xy"
    b = BULGE
    return [(x + r, y, 0), (x + w - r, y, b), (x + w, y + r, 0), (x + w, y + h - r, b),
            (x + w - r, y + h, 0), (x + r, y + h, b), (x, y + h - r, 0), (x, y + r, b)], "xyb"


def salvar(nome, itens, pasta):
    """Grava pasta/nome.dxf e pasta/nome.svg. Retorna dict com tamanho (mm), escala e metricas."""
    itens, w, h, esc, girou = ajustar_chapa(itens)
    nativos = [(l, n) for l, _, n in itens if n]
    assert all(n for l, _, n in itens if l == CORTE), f"{nome}: corte so com circulo/retangulo nativo"
    gr_poly = unary_union([g for l, g, n in itens if l == GRAV and not (n and n[0] == "c")])
    gr_poly = gr_poly.buffer(0) if not gr_poly.is_empty else gr_poly
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    doc.layers.add(CORTE, color=1)
    doc.layers.add(GRAV, color=7)
    msp = doc.modelspace()
    svg_c, svg_g = [], []
    for lay, n in nativos:
        alvo = svg_c if lay == CORTE else svg_g
        if n[0] == "c":
            msp.add_circle((n[1], n[2]), n[3], dxfattribs={"layer": lay})
            alvo.append(f'<circle cx="{n[1]:.3f}" cy="{h - n[2]:.3f}" r="{n[3]:.3f}"/>')
        elif lay == CORTE:
            pts, fmt = _rr_pts(*n[1:5], n[5])
            msp.add_lwpolyline(pts, format=fmt, close=True, dxfattribs={"layer": lay})
            alvo.append(f'<rect x="{n[1]:.3f}" y="{h - n[2] - n[4]:.3f}" width="{n[3]:.3f}" height="{n[4]:.3f}" rx="{n[5]:.3f}"/>')
    aneis = list(_aneis(gr_poly))
    for a in aneis:
        msp.add_lwpolyline(a, close=True, dxfattribs={"layer": GRAV})
    doc.saveas(Path(pasta) / f"{nome}.dxf")
    d = " ".join("M" + " L".join(f"{x:.3f},{h - y:.3f}" for x, y in a) + " Z" for a in aneis)
    if d:
        svg_g.insert(0, f'<path d="{d}"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}mm" height="{h:.2f}mm" viewBox="0 0 {w:.3f} {h:.3f}">\n'
           f'<title>{nome}</title><desc>Unidades mm. Vermelho=CORTE, preto=GRAVACAO. Chapa {p.LASER_E} mm.</desc>\n'
           f'<g id="CORTE" fill="none" stroke="#ff0000" stroke-width="0.1">{"".join(svg_c)}</g>\n'
           f'<g id="GRAVACAO" fill="#000000" fill-rule="evenodd" stroke="none">{"".join(svg_g)}</g>\n</svg>\n')
    (Path(pasta) / f"{nome}.svg").write_text(svg, encoding="utf-8")
    cm = unary_union([g for l, g, _ in itens if l == CORTE])
    gr = unary_union([g for l, g, _ in itens if l == GRAV])
    return {"w": w, "h": h, "escala": esc, "girou": girou, "corte_mm": cm.boundary.length if not cm.is_empty else 0.0,
            "grav_mm2": gr.area if not gr.is_empty else 0.0}
