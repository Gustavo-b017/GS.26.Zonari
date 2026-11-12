"""Curvas do laser: matplotlib Path (retas + Bezier) -> SVG (M/L/Q/C/Z nativos) e DXF (LWPOLYLINE fechada com bulge,
Bezier convertida em ARCOS por ajuste de arco unico / biarco, tolerancia TOL = 0,05 mm). Sem SPLINE (compatibilidade RDWorks/LaserCAD)."""
import math

import numpy as np
from matplotlib.path import Path

TOL = 0.1        # mm, desvio maximo padrao arco x Bezier (< metade da largura do traco do laser)
MIN_SEG = 0.05   # mm, menor segmento admitido
ANG_MAX = math.radians(8)   # descontinuidade de tangente aceita ao fundir curvas num arco
MAXRUN = 10      # curvas consecutivas candidatas a um arco so
NREF = 14        # amostras por Bezier para medir o desvio


def _seg_list(path):
    """Contornos do Path: listas de segmentos ('L',p0,p1) | ('Q',p0,q,p1) | ('C',p0,c1,c2,p1), todos fechados."""
    out, cur, ini, pos = [], None, None, None

    def fecha():
        if cur is not None:
            if math.dist(pos, ini) > 1e-9:
                cur.append(("L", pos, ini))
            if cur:
                out.append(cur)

    for v, c in path.iter_segments(simplify=False, curves=True):
        pts = [np.array(v[i:i + 2], float) for i in range(0, len(v), 2)]
        if c == Path.MOVETO:
            fecha()
            cur, ini, pos = [], pts[0], pts[0]
        elif c == Path.CLOSEPOLY:
            fecha()
            cur = None
        elif c == Path.LINETO:
            if math.dist(pos, pts[0]) > 1e-9:
                cur.append(("L", pos, pts[0]))
            pos = pts[0]
        else:
            cur.append(({Path.CURVE3: "Q", Path.CURVE4: "C"}[c], pos, *pts))
            pos = pts[-1]
    fecha()
    return out


def _cubica(s):
    if s[0] == "Q":
        _, p0, q, p1 = s
        return ("C", p0, p0 + 2 / 3 * (q - p0), p1 + 2 / 3 * (q - p1), p1)
    return s


def _bez(s, t):
    _, a, b, c, d = s
    t = np.asarray(t)[:, None]
    return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d


def _unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else None


def _tang(s):
    """Tangentes unitarias (inicio, fim) de uma cubica."""
    _, a, b, c, d = s
    t0 = next((u for u in (_unit(b - a), _unit(c - a), _unit(d - a)) if u is not None), None)
    t1 = next((u for u in (_unit(d - c), _unit(d - b), _unit(d - a)) if u is not None), None)
    return t0, t1


def _ang(u, v):
    """Angulo orientado u -> v."""
    return math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)


def _rot(u, a):
    c, s = math.cos(a), math.sin(a)
    return np.array([c * u[0] - s * u[1], s * u[0] + c * u[1]])


def _centro(p, q, b):
    ch = np.linalg.norm(q - p)
    u = (q - p) / ch
    return (p + q) / 2 + np.array([-u[1], u[0]]) * ch * (1 - b * b) / (4 * b)


def _dist_arco(pt, p, q, b):
    """Distancia do ponto ao arco (p -> q, bulge b)."""
    if abs(b) < 1e-9:
        d, w = q - p, pt - p
        t = min(1.0, max(0.0, (w @ d) / (d @ d)))
        return float(np.linalg.norm(w - t * d))
    cen = _centro(p, q, b)
    a0 = math.atan2(*(p - cen)[::-1])
    rel = ((math.atan2(*(pt - cen)[::-1]) - a0) * (1 if b > 0 else -1)) % (2 * math.pi)
    if rel <= 4 * math.atan(abs(b)):
        return abs(float(np.linalg.norm(pt - cen)) - float(np.linalg.norm(p - cen)))
    return min(float(np.linalg.norm(pt - p)), float(np.linalg.norm(pt - q)))


def _arco_pts(p, q, b, n=8):
    """Pontos amostrados do arco (para medir o desvio inverso)."""
    if abs(b) < 1e-9:
        return [p + (q - p) * k / n for k in range(n + 1)]
    cen, sw = _centro(p, q, b), 4 * math.atan(b)
    return [cen + _rot(p - cen, sw * k / n) for k in range(n + 1)]


def _dist_poli(pt, poli):
    a, d = poli[:-1], poli[1:] - poli[:-1]
    t = np.clip(((pt - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-18), 0, 1)
    return float(np.min(np.linalg.norm(pt - (a + t[:, None] * d), axis=1)))


def _ref(segs):
    return np.vstack([_bez(s, np.linspace(0, 1, NREF)) for s in segs])


def _ok(arcos, ref, tol):
    """arcos = [(p,q,b)]: cada ponto da curva a <= TOL de algum arco e cada arco a <= TOL da curva."""
    if any(abs(b) > 1 for _, _, b in arcos):
        return False
    if any(min(_dist_arco(r, p, q, b) for p, q, b in arcos) > tol for r in ref):
        return False
    return all(_dist_poli(x, ref) <= tol for p, q, b in arcos for x in _arco_pts(p, q, b))


def _um_arco(run, tol):
    """Bulge do arco unico (extremos + ponto medio da curva) que substitui 'run', ou None se exceder TOL/ANG_MAX."""
    p, q = run[0][1], run[-1][4]
    ref = _ref(run)
    m = ref[len(ref) // 2]
    t0, _ = _tang(run[0])
    _, t1 = _tang(run[-1])
    ch, u1, u2 = _unit(q - p), _unit(m - p), _unit(q - m)
    if ch is None or u1 is None or u2 is None or t0 is None or t1 is None:
        return None
    b = math.tan(_ang(u1, u2) / 2)   # corda p-m -> m-q gira metade do giro total do arco
    phi = 2 * math.atan(b)           # tangente inicial = corda girada -phi; final = +phi
    if abs(_ang(_rot(ch, -phi), t0)) > ANG_MAX or abs(_ang(_rot(ch, phi), t1)) > ANG_MAX:
        return None
    return b if _ok([(p, q, b)], ref, tol) else None


def _junta(t0, t1, p0, p1):
    """Ponto de juncao do biarco (metodo d igual nos dois lados) ou None."""
    v, sm = p1 - p0, t0 + t1
    a, b, c = 2 * (t0 @ t1 - 1), -2 * (v @ sm), v @ v
    if abs(a) < 1e-9:
        d = c / -b if b else None
    else:
        d = (-b - math.sqrt(max(b * b - 4 * a * c, 0))) / (2 * a)
    return (p0 + p1 + d * (t0 - t1)) / 2 if d and d > 0 else None


def _biarco(s, tol, prof=0):
    """Cubica -> lista de (ponto, bulge) sem o ponto final: biarco, dividindo a curva se exceder TOL."""
    _, p0, c1, c2, p1 = s
    t0, t1 = _tang(s)
    if t0 is not None and t1 is not None and np.linalg.norm(p1 - p0) > 1e-9:
        j = _junta(t0, t1, p0, p1)
        u1, u2 = (_unit(j - p0), _unit(p1 - j)) if j is not None else (None, None)
        if u1 is not None and u2 is not None:
            b1, b2 = math.tan(_ang(t0, u1) / 2), math.tan(_ang(u2, t1) / 2)
            if _ok([(p0, j, b1), (j, p1, b2)], _ref([s]), tol):
                return [(p0, b1), (j, b2)]
    if prof >= 6:
        return [(p0, 0.0)]
    m01, m12, m23 = (p0 + c1) / 2, (c1 + c2) / 2, (c2 + p1) / 2
    m012, m123 = (m01 + m12) / 2, (m12 + m23) / 2
    mid = (m012 + m123) / 2
    return _biarco(("C", p0, m01, m012, mid), tol, prof + 1) + _biarco(("C", mid, m123, m23, p1), tol, prof + 1)


def _contorno(segs, tol):
    pts, i, n = [], 0, len(segs)
    while i < n:
        if segs[i][0] == "L":
            pts.append((segs[i][1], 0.0))
            i += 1
            continue
        run = [_cubica(segs[i])]
        while len(run) < MAXRUN and i + len(run) < n and segs[i + len(run)][0] != "L":
            run.append(_cubica(segs[i + len(run)]))
        for k in range(len(run), 0, -1):
            b = _um_arco(run[:k], tol)
            if b is not None:
                pts.append((run[0][1], b))
                i += k
                break
        else:
            pts += _biarco(run[0], tol)
            i += 1
    out = []
    for p, b in pts:   # remove segmentos < MIN_SEG (o arco do vertice descartado passa para o anterior)
        if out and np.linalg.norm(p - out[-1][0]) < MIN_SEG:
            out[-1] = (out[-1][0], b)
        else:
            out.append((p, b))
    while len(out) > 2 and np.linalg.norm(out[0][0] - out[-1][0]) < MIN_SEG:
        out.pop()
    return [(float(p[0]), float(p[1]), b) for p, b in out] if len(out) >= 2 else []


def lwpolylines(path, tol=TOL):
    """Contornos fechados do Path como listas de (x, y, bulge) para LWPOLYLINE (desvio maximo tol, mm)."""
    return [c for c in (_contorno(s, tol) for s in _seg_list(path)) if c]


def poligonos(path, n=16):
    """Contornos achatados, so para geometria auxiliar (limites, area, previa); nunca exportados."""
    out = []
    for segs in _seg_list(path):
        pts = []
        for s in segs:
            pts += [s[1]] if s[0] == "L" else list(_bez(_cubica(s), np.linspace(0, 1, n, endpoint=False)))
        out.append(np.array(pts))
    return out


def svg_path(path, h):
    """Atributo d do <path>: M/L/Q/C/Z com as curvas nativas (y invertido: SVG cresce para baixo)."""
    f = lambda q: f"{q[0]:.3f},{h - q[1]:.3f}"
    d = []
    for segs in _seg_list(path):
        d.append("M" + f(segs[0][1]))
        d += [s[0] + " ".join(f(q) for q in s[2:]) for s in segs]
        d.append("Z")
    return " ".join(d)
