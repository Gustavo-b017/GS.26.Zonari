"""Pecas de TESTE DE ENCAIXE (fabricar antes das reais): canto (+Y,+Z) da moldura e do painel, cortados das MESMAS
funcoes das pecas reais (pecas_leitura.moldura, laser.furos_painel), com o furo M3 real, o escareado e o rebaixo."""
import numpy as np
from trimesh import transformations as tf

import parametros as p
from geom import I, box, para_mesa
from laser import furos_painel
from laser_io import CORTE, circ, grav, rr, rrpath

TESTE_NOME = "teste_encaixe"


def moldura_teste(moldura):
    """Recorta o canto da moldura (malha local) e orienta como a real (piso na mesa). Um furo M3 + escareado."""
    tw, th = p.TESTE_CANTO
    y0, z0 = p.CX_L / 2 - tw, p.CX_A / 2 - th        # o canto do painel; a moldura segue ate a borda externa
    lo, hi = moldura.bounds
    corte = box((hi[0] - lo[0] + 2, hi[1] - y0 + 1, hi[2] - z0 + 1), c=((hi[0] + lo[0]) / 2, (hi[1] + y0) / 2, (hi[2] + z0) / 2))
    return para_mesa(I(moldura, corte), tf.rotation_matrix(np.pi / 2, [0, 1, 0]))


def painel_teste():
    """Canto do painel (mesmo furo M3 e canto R3) + 3 linhas de gravacao de amostra + quadrado de 20 mm para medir o kerf."""
    tw, th = p.TESTE_CANTO
    x0, y0 = p.CX_L - tw, p.CX_A - th
    it = [rr(CORTE, x0, y0, tw, th, 3)]
    it += [circ(CORTE, x, y, p.M3_FURO) for x, y in furos_painel() if x >= x0 and y >= y0]
    it += [grav(rrpath(x0 + 3, y0 + 3 + 2.5 * i, 20, e)) for i, e in enumerate((0.2, 0.5, 1.0))]   # linhas de 0,2 / 0,5 / 1,0 mm
    it.append(rr(CORTE, x0 - 25, y0, 20, 20))                                                         # kerf = 20 - medido
    return it
