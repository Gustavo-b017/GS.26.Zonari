import cv2
import numpy as np

from pipeline.perspectiva import corrigir, detectar_cantos
from sintetico.layouts import enel
from sintetico.dados import sortear_numeros, sortear_titular
from sintetico.foto import fotografar
import random


def test_cantos_detectados_sem_coordenadas_fixas():
    rng = random.Random(3)
    doc = np.array(enel(sortear_titular(rng), sortear_numeros(rng), rng))[..., ::-1].copy()
    jpeg, reais = fotografar(doc, np.random.default_rng(3), "media")
    foto = cv2.imdecode(np.frombuffer(jpeg, np.uint8), cv2.IMREAD_COLOR)
    cantos, metodo = detectar_cantos(foto)
    assert cantos is not None
    erro = np.linalg.norm(cantos - np.float32(reais), axis=1).max() / np.hypot(*foto.shape[:2])
    assert erro < 0.02
    corrigida, _, _ = corrigir(foto)
    assert corrigida.shape[1] == 1240  # A4 normalizado


def test_sem_documento_devolve_original():
    vazio = np.full((600, 400, 3), 120, np.uint8)
    corrigida, cantos, _ = corrigir(vazio)
    assert cantos is None and corrigida is vazio
