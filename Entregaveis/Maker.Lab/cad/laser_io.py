"""Itens 2D de laser e exportacao DXF/SVG leves. Item = (camada, geometria shapely auxiliar, nativo).
nativo: ("c", x, y, r) circulo | ("rr", x, y, w, h, r) retangulo de CORTE (r>0 = cantos em arco) | ("path", Path, tol) gravacao em curvas.
CORTE (vermelho, DXF cor 1) = CIRCLE e LWPOLYLINE (bulge ou linhas retas, ex.: linguetas). GRAVACAO (preto, cor 7) = CIRCLE + Paths (texto, icone, molduras):
SVG com Bezier nativa (M/L/Q/C/Z), DXF com LWPOLYLINE fechada + bulge (Bezier -> arcos, laser_curvas.py); preenchimento par/impar
(contorno externo + furos internos, sem sobreposicao). A shapely `g` serve so a limites, area e previa."""
import math
from pathlib import Path

import ezdxf
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path as MPath
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import parametros as p
from laser_curvas import TOL, lwpolylines, poligonos, svg_path
from verificar_laser import corte_x_gravacao

CORTE, GRAV = "CORTE", "GRAVACAO"
BULGE = math.tan(math.pi / 8)   # arco de 90 graus
KAPPA = 0.5522847498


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


def rrpath(x, y, w, h, r=0.0):
    """Retangulo (cantos em Bezier quarto de circulo se r>0) como Path fechado."""
    if r <= 0:
        v = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
        return MPath(v, [MPath.MOVETO] + [MPath.LINETO] * 3 + [MPath.CLOSEPOLY])
    k, X, Y = KAPPA * r, x + w, y + h
    v = [(x + r, y), (X - r, y), (X - r + k, y), (X, y + r - k), (X, y + r), (X, Y - r), (X, Y - r + k), (X - r + k, Y), (X - r, Y),
         (x + r, Y), (x + r - k, Y), (x, Y - r + k), (x, Y - r), (x, y + r), (x, y + r - k), (x + r - k, y), (x + r, y), (x + r, y)]
    c = [MPath.MOVETO, MPath.LINETO] + [MPath.CURVE4] * 3 + [MPath.LINETO] + [MPath.CURVE4] * 3 + [MPath.LINETO] + [MPath.CURVE4] * 3 \
        + [MPath.LINETO] + [MPath.CURVE4] * 3 + [MPath.CLOSEPOLY]
    return MPath(v, c)


def texto(s, x, y, size, anc="l", negrito=False):
    """Contornos da fonte como Path com Bezier (sem achatar). y = linha de base; size = altura do em (mm)."""
    fp = FontProperties(family="DejaVu Sans", weight="bold" if negrito else "normal")
    t = TextPath((0, 0), s, size=size, prop=fp)
    x0, _, x1, _ = t.get_extents().extents[[0, 1, 2, 3]]
    dx = {"l": x - x0, "r": x - x1, "c": x - (x0 + x1) / 2}[anc]
    return t.transformed(Affine2D().translate(dx, y))


def _geom(path):
    """Geometria shapely auxiliar do Path (regra par/impar)."""
    g = Polygon()
    for r in poligonos(path):
        if len(r) >= 3:
            g = g.symmetric_difference(Polygon(r).buffer(0))
    return g


def grav(*paths, tol=TOL):
    """Item de gravacao a partir de um ou mais Paths (contornos unidos; par/impar). tol = desvio maximo dos arcos no DXF (mm)."""
    path = MPath.make_compound_path(*paths)
    return (GRAV, _geom(path), ("path", path, tol))


def corte_poly(pts):
    """Contorno de CORTE em linhas retas (ex.: chapa com linguetas): LWPOLYLINE fechada sem bulge; SVG <path> sem preenchimento."""
    pts = list(pts)
    path = MPath(pts + [pts[0]], [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 1) + [MPath.CLOSEPOLY])
    return (CORTE, Polygon(pts), ("path", path, TOL))


def mover(itens, M):
    """Aplica a matriz afim [a,b,d,e,xo,yo] (so rotacao de 90 graus + escala uniforme + translacao) a geometria e nativos."""
    a, b, d, e, xo, yo = M
    s = math.sqrt(abs(a * e - b * d))
    pt = lambda x, y: (a * x + b * y + xo, d * x + e * y + yo)
    out = []
    for lay, g, nat in itens:
        g = affinity.affine_transform(g, M)
        if nat[0] == "c":
            nat = ("c", *pt(nat[1], nat[2]), nat[3] * s)
        elif nat[0] == "path":
            nat = ("path", nat[1].transformed(Affine2D.from_values(a, d, b, e, xo, yo)), nat[2])
        else:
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


def _rr_pts(x, y, w, h, r):
    if r <= 0:
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], "xy"
    b = BULGE
    return [(x + r, y, 0), (x + w - r, y, b), (x + w, y + r, 0), (x + w, y + h - r, b),
            (x + w - r, y + h, 0), (x + r, y + h, b), (x, y + h - r, 0), (x, y + r, b)], "xyb"


def salvar(nome, itens, pasta, esp=None):
    """Grava pasta/nome.dxf e pasta/nome.svg. Retorna dict com tamanho (mm), escala e metricas."""
    itens, w, h, esc, girou = ajustar_chapa(itens)
    corte_x_gravacao(nome, itens)
    doc = ezdxf.new("R2000")
    doc.units = ezdxf.units.MM
    doc.layers.add(CORTE, color=1)
    doc.layers.add(GRAV, color=7)
    msp = doc.modelspace()
    svg_c, svg_g = [], []
    for lay, _, n in itens:
        alvo = svg_c if lay == CORTE else svg_g
        at = {"layer": lay}
        if n[0] == "c":
            msp.add_circle((n[1], n[2]), n[3], dxfattribs=at)
            alvo.append(f'<circle cx="{n[1]:.3f}" cy="{h - n[2]:.3f}" r="{n[3]:.3f}"/>')
        elif n[0] == "path":
            for c in lwpolylines(n[1], n[2]):
                msp.add_lwpolyline(c, format="xyb", close=True, dxfattribs=at)
            alvo.append(f'<path d="{svg_path(n[1], h)}"/>')
        else:
            pts, fmt = _rr_pts(*n[1:5], n[5])
            msp.add_lwpolyline(pts, format=fmt, close=True, dxfattribs=at)
            alvo.append(f'<rect x="{n[1]:.3f}" y="{h - n[2] - n[4]:.3f}" width="{n[3]:.3f}" height="{n[4]:.3f}" rx="{n[5]:.3f}"/>')
    doc.saveas(Path(pasta) / f"{nome}.dxf")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}mm" height="{h:.2f}mm" viewBox="0 0 {w:.3f} {h:.3f}">\n'
           f'<title>{nome}</title><desc>Unidades mm. Vermelho=CORTE, preto=GRAVACAO. Chapa {esp or p.LASER_E} mm.</desc>\n'
           f'<g id="CORTE" fill="none" stroke="#ff0000" stroke-width="0.1">{"".join(svg_c)}</g>\n'
           f'<g id="GRAVACAO" fill="#000000" fill-rule="evenodd" stroke="none">{"".join(svg_g)}</g>\n</svg>\n')
    (Path(pasta) / f"{nome}.svg").write_text(svg, encoding="utf-8")
    cm = unary_union([g for l, g, _ in itens if l == CORTE])
    gr = unary_union([g for l, g, _ in itens if l == GRAV])
    return {"w": w, "h": h, "escala": esc, "girou": girou, "corte_mm": cm.boundary.length if not cm.is_empty else 0.0,
            "grav_mm2": gr.area if not gr.is_empty else 0.0}
