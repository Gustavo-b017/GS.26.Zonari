"""Detecção automática dos 4 cantos do documento (Canny + findContours + approxPolyDP) e
correção de perspectiva (getPerspectiveTransform + warpPerspective). Sem coordenadas fixas."""
import cv2
import numpy as np

LARGURA_SAIDA = 1240
RAZAO_A4 = 1754 / 1240
ALTURA_SAIDA = int(LARGURA_SAIDA * RAZAO_A4)


def ordenar_cantos(pts):
    """Ordem: sup-esq, sup-dir, inf-dir, inf-esq."""
    pts = np.asarray(pts, np.float32).reshape(4, 2)
    s, d = pts.sum(1), np.diff(pts, axis=1).ravel()
    return np.float32([pts[s.argmin()], pts[d.argmin()], pts[s.argmax()], pts[d.argmax()]])


def _razao_a4(q):
    """True se o quadrilátero tem proporção de A4 (tolerância 20%): descarta contornos que pegaram sombra/mesa."""
    tl, tr, br, bl = ordenar_cantos(q)
    larg = max(np.linalg.norm(tr - tl), np.linalg.norm(br - bl))
    alt = max(np.linalg.norm(bl - tl), np.linalg.norm(br - tr))
    return 0.8 < alt / larg / RAZAO_A4 < 1.25


def _quad(contorno, area_img):
    """Reduz um contorno a 4 vértices; aceita só se ocupar 20-98% da imagem e tiver proporção de A4."""
    hull = cv2.convexHull(contorno)
    per = cv2.arcLength(hull, True)
    for eps in (0.015, 0.02, 0.03, 0.045, 0.06, 0.08):
        ap = cv2.approxPolyDP(hull, eps * per, True)
        if len(ap) == 4 and 0.20 < cv2.contourArea(ap) / area_img < 0.98 and _razao_a4(ap):
            return ap.reshape(4, 2)
    return None


def mascaras(img):
    """Passos 0-2 da detecção: devolve (imagem reduzida, fator de escala, {método: máscara binária}).
    Exposto para a evidência etapa a etapa (avaliacao/etapas.py)."""
    h, w = img.shape[:2]
    k = 800 / max(h, w)
    peq = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    cinza = cv2.GaussianBlur(cv2.cvtColor(peq, cv2.COLOR_BGR2GRAY), (7, 7), 0)

    # 0) segmentação por cor de fundo: distância em Lab até a mediana da moldura da foto (a mesa).
    #    Robusta a cabeçalhos escuros no papel, que quebram o Otsu e as bordas.
    lab = cv2.cvtColor(cv2.GaussianBlur(peq, (7, 7), 0), cv2.COLOR_BGR2LAB).astype(np.float32)
    moldura = np.concatenate([lab[:12].reshape(-1, 3), lab[-12:].reshape(-1, 3),
                              lab[:, :12].reshape(-1, 3), lab[:, -12:].reshape(-1, 3)])
    dist = np.linalg.norm(lab - np.median(moldura, axis=0), axis=2)
    fundo = (dist > 35).astype(np.uint8) * 255
    fundo = cv2.morphologyEx(fundo, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
    fundo = cv2.morphologyEx(fundo, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    # 1) bordas: Canny + fechamento para unir a borda do papel
    bordas = cv2.dilate(cv2.Canny(cinza, 40, 120), np.ones((3, 3), np.uint8), iterations=2)
    bordas = cv2.morphologyEx(bordas, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    # 2) máscara do papel (claro x mesa) por Otsu
    _, otsu = cv2.threshold(cinza, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    otsu = cv2.morphologyEx(otsu, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
    otsu = cv2.morphologyEx(otsu, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    return peq, k, {"fundo": fundo, "canny": bordas, "otsu": otsu}


def detectar_cantos(img):
    """Retorna (cantos 4x2 na escala original | None, método)."""
    peq, k, masks = mascaras(img)
    area = peq.shape[0] * peq.shape[1]
    achados = []  # (área, quad, método): cada método pode errar (sombra, cabeçalho escuro); o papel é o maior quad válido
    for nome, mascara in masks.items():
        cs, _ = cv2.findContours(mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in sorted(cs, key=cv2.contourArea, reverse=True)[:5]:
            q = _quad(c, area)
            if q is not None:
                achados.append((cv2.contourArea(q.astype(np.float32)), q, nome))
                break
    if not achados:
        return None, "nenhum"
    _, q, nome = max(achados, key=lambda a: a[0])
    return ordenar_cantos(q / k), nome


def corrigir(img):
    """Retorna (imagem retificada, cantos | None, método). Sem quadrilátero => devolve a imagem original."""
    cantos, metodo = detectar_cantos(img)
    if cantos is None:
        return img, None, metodo
    destino = np.float32([[0, 0], [LARGURA_SAIDA - 1, 0],
                          [LARGURA_SAIDA - 1, ALTURA_SAIDA - 1], [0, ALTURA_SAIDA - 1]])
    M = cv2.getPerspectiveTransform(cantos, destino)
    return cv2.warpPerspective(img, M, (LARGURA_SAIDA, ALTURA_SAIDA), flags=cv2.INTER_CUBIC), cantos, metodo
