"""Primitivas CSG (trimesh + manifold3d)."""
import numpy as np
import trimesh
from shapely.geometry import Polygon
from trimesh import transformations as tf

ENG = "manifold"


def box(ext, c=(0, 0, 0)):
    m = trimesh.creation.box(extents=ext)
    m.apply_translation(c)
    return m


def cyl(r, h, c=(0, 0, 0), axis="z", n=48):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=n)
    if axis == "x":
        m.apply_transform(tf.rotation_matrix(np.pi / 2, [0, 1, 0]))
    elif axis == "y":
        m.apply_transform(tf.rotation_matrix(np.pi / 2, [1, 0, 0]))
    m.apply_translation(c)
    return m


def furo_escareado(r, R, c, n=24, fundo=2.5, sobra=0.1):
    """Cortador de furo passante (raio r) + escareado 90 graus (raio R na face), eixo X, frente = +X.
    c = (x da face, y, z). Corpo unico feito de aneis (sem booleana cone x cilindro: nao gera triangulos degenerados no STL)."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    anel = lambda rad, u: np.c_[np.full(n, u), rad * np.cos(a), rad * np.sin(a)]
    v = np.vstack([anel(r, -fundo), anel(r, -(R - r)), anel(R + sobra, sobra), [[-fundo, 0, 0], [sobra, 0, 0]]])
    f = []
    for k in range(2):
        for i in range(n):
            p0, p1 = k * n + i, k * n + (i + 1) % n
            f += [[p0, p0 + n, p1 + n], [p0, p1 + n, p1]]
    for i in range(n):
        j = (i + 1) % n
        f += [[3 * n, i, j], [3 * n + 1, 2 * n + j, 2 * n + i]]
    m = trimesh.Trimesh(v, f, process=False)
    if m.volume < 0:
        m.invert()
    m.apply_translation(c)
    return m


def U(*a):
    return trimesh.boolean.union(list(a), engine=ENG)


def D(a, *b):
    return trimesh.boolean.difference([a, *b], engine=ENG)


def I(*a):
    return trimesh.boolean.intersection(list(a), engine=ENG)


def prisma_xz(pts, y0, y1):
    """Extrude poligono (x,z) ao longo de Y entre y0 e y1."""
    m = trimesh.creation.extrude_polygon(Polygon(pts), y1 - y0)
    m.apply_transform(tf.rotation_matrix(np.pi / 2, [1, 0, 0]))  # (x,y,z)->(x,-z,y)
    m.apply_translation((0, y1, 0))
    return m


def mover(m, d):
    m = m.copy()
    m.apply_translation(d)
    return m


def transformar(m, T):
    m = m.copy()
    m.apply_transform(T)
    return m


def para_mesa(m, T=None):
    """Orienta a peca para impressao: aplica T, centra em XY e assenta em z=0."""
    m = transformar(m, T) if T is not None else m.copy()
    lo, hi = m.bounds
    m.apply_translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    return m
