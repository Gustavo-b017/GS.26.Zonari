"""Malhas auxiliares so para render: tela simulada (gravacao do laser em relevo raso) e silhueta de pessoa 1,70 m."""
import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import Point, box as sbox
from shapely.ops import unary_union

import parametros as p
import laser
import pecas_leitura as m1

# plano local (lx, ly, profundidade) -> mundo (X = prof, Y = lx, Z = ly): permutacao ciclica, det +1
_PERM = np.eye(4)
_PERM[:3, :3] = [[0, 0, 1], [1, 0, 0], [0, 1, 0]]


def _extrude(geom, h):
    ms = [trimesh.creation.extrude_polygon(g, h) for g in getattr(geom, "geoms", [geom]) if g.geom_type == "Polygon" and not g.is_empty]
    return trimesh.util.concatenate(ms)


def tela_gravacao(rel=0.4):
    """Camada GRAV de painel_frontal() em relevo de 0,4 mm sobre a face frontal do painel (coords locais do modulo)."""
    g = unary_union([g for lay, g, _ in laser.painel_frontal() if lay == laser.GRAV]).buffer(0)
    m = _extrude(g, rel)
    m.apply_translation((-p.CX_L / 2, -p.CX_A / 2, 0))        # centra
    m.apply_transform(_PERM)
    m.apply_translation((m1.XP + p.LASER_E, 0, 0))
    return m


def placa_gravacao(rel=0.4):
    """Gravacao de placa_rota() em relevo raso sobre a face frontal da placa (mundo: placa no totem, face +X)."""
    g = unary_union([g for lay, g, _ in laser.placa_rota() if lay == laser.GRAV]).buffer(0)
    m = _extrude(g, rel)
    m.apply_translation((-p.PLACA_W / 2, p.PLACA_Z0, 0))
    m.apply_transform(_PERM)
    m.apply_translation((p.TOTEM_P / 2 + p.EVA_E + p.LASER_E, 0, 0))
    return m


def pessoa(x, y, h=1700.0, esp=30.0):
    """Silhueta simples (extrusao 2D de poligonos) de pessoa em pe, pes em z=0, olhando para +X."""
    k = h / 1700.0
    cabeca = Point(0, 1600).buffer(100, quad_segs=24)
    tronco = sbox(-190, 880, 190, 1470).buffer(40, quad_segs=8)
    pescoco = sbox(-35, 1460, 35, 1520)
    pernas = [sbox(-150, 0, -15, 900), sbox(15, 0, 150, 900)]
    bracos = [sbox(-265, 850, -205, 1430).buffer(15, quad_segs=6), sbox(205, 850, 265, 1430).buffer(15, quad_segs=6)]
    g = affinity.scale(unary_union([cabeca, tronco, pescoco, *pernas, *bracos]), k, k, origin=(0, 0))
    m = _extrude(g, esp)
    m.apply_transform(_PERM)
    m.apply_translation((x - esp / 2, y, 0))
    return m
