import random

import cv2
import numpy as np

from avaliacao import robustez
from avaliacao.etapas import figura
from sintetico import comum, foto, layouts
from sintetico.dados import sortear_numeros, sortear_titular


def _doc():
    rng = random.Random(1)
    return np.array(layouts.LAYOUTS["enel"](sortear_titular(rng), sortear_numeros(rng), rng))


def test_parametrizado_restaura_gerador_padrao():
    antes = _doc()
    niveis = dict(foto.NIVEIS)
    with robustez.parametrizado({"subs": robustez.ANC, "fonte": ("cour.ttf", "courbd.ttf")}):
        if robustez.fonte_existe({"fonte": ("cour.ttf", "courbd.ttf")}):
            assert not np.array_equal(antes, _doc())  # a variante realmente muda a imagem
        assert "angulo25" in foto.NIVEIS
    assert np.array_equal(antes, _doc()) and foto.NIVEIS == niveis and comum.fonte.__name__ == "fonte"


def test_figura_etapas_sobre_imagem_gerada(mini_dataset):
    pasta, gab = mini_dataset
    fig = figura(cv2.imread(str(pasta / gab["enel"]["arquivo"])), "teste")
    assert len(fig.axes) == 10  # 9 painéis + faixa de candidatos
