"""Pré-processamento para OCR: cinza, remoção de sombra/iluminação desigual, CLAHE, denoise,
limiar adaptativo e deskew residual."""
import cv2
import numpy as np


def para_cinza(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img


def normalizar_iluminacao(cinza):
    """Estima o fundo (papel sem texto) por fechamento + mediana e divide: tira sombra e gradiente de luz."""
    fundo = cv2.morphologyEx(cinza, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    fundo = cv2.medianBlur(fundo, 51)
    return cv2.divide(cinza, fundo, scale=255)


def clahe(cinza):
    """Equalização adaptativa de contraste (CLAHE) sobre a imagem já normalizada."""
    return cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(cinza)


def binarizar(cinza):
    """Limiar adaptativo gaussiano (alternativa ao Otsu global, que falha com iluminação irregular)."""
    return cv2.adaptiveThreshold(cinza, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 15)


def deskew(cinza, limite=5.0):
    """Corrige inclinação residual (<= limite graus) pelo minAreaRect dos pixels de tinta."""
    tinta = cv2.findNonZero(cv2.bitwise_not(binarizar(cinza)))
    if tinta is None:
        return cinza, 0.0
    ang = cv2.minAreaRect(tinta)[-1]
    ang = ang - 90 if ang > 45 else ang
    if abs(ang) < 0.3 or abs(ang) > limite:
        return cinza, 0.0
    h, w = cinza.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    return cv2.warpAffine(cinza, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), float(ang)


def cabecalho_invertido(cinza, fracao=0.2):
    """Faixa superior (logo/título costuma ser texto claro sobre fundo colorido): Otsu + inversão se o fundo for escuro.
    Tesseract lê mal texto claro sobre escuro; a faixa vai a uma segunda leitura só para identificar a empresa."""
    faixa = cinza[: int(cinza.shape[0] * fracao)]
    _, b = cv2.threshold(faixa, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return b if b.mean() > 127 else cv2.bitwise_not(b)


# Variantes comparadas no estudo de ablação (avaliacao/ablacao.py). A usada em produção é PADRAO.
VARIANTES = {
    "cinza": lambda c: c,
    "iluminacao": normalizar_iluminacao,
    "iluminacao+mediana": lambda c: cv2.medianBlur(normalizar_iluminacao(c), 3),
    "iluminacao+clahe+mediana": lambda c: cv2.medianBlur(clahe(normalizar_iluminacao(c)), 3),
    "binaria_adaptativa": lambda c: binarizar(normalizar_iluminacao(c)),
    "binaria_otsu": lambda c: cv2.threshold(c, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1],
}
PADRAO = "iluminacao+mediana"  # melhor no estudo de ablação (diferença pequena: 45 imagens)
