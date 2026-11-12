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
