"""Checagem automatica de todas as pecas de laser: linha de corte (furo/contorno) nao pode tocar a gravacao."""
from shapely.ops import unary_union

import parametros as p


def corte_x_gravacao(nome, itens):
    """Falha se algum CORTE (contorno de furo ou da peca) ficar a menos de LASER_DIST_MIN mm de qualquer GRAVACAO."""
    grav = [g for lay, g, _ in itens if lay == "GRAVACAO" and not g.is_empty]
    if not grav:
        return
    gr = unary_union(grav)
    for lay, g, nat in itens:
        if lay == "CORTE":
            d = g.boundary.distance(gr)
            assert d >= p.LASER_DIST_MIN, (f"{nome}: corte {nat[0]} em ({g.centroid.x:.1f}, {g.centroid.y:.1f}) "
                                          f"a {d:.2f} mm da gravacao (minimo {p.LASER_DIST_MIN} mm): mover furo ou texto")
