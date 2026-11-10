"""Helpers de desenho (PIL) compartilhados pelos layouts de fatura."""
import random

from PIL import Image, ImageDraw, ImageFont

LARGURA, ALTURA = 1240, 1754  # A4 a 150 dpi
_FONTES = ["arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"]
_FONTES_B = ["arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]


def fonte(tam: int, negrito: bool = False) -> ImageFont.FreeTypeFont:
    for nome in (_FONTES_B if negrito else _FONTES):
        try:
            return ImageFont.truetype(nome, tam)
        except OSError:
            continue
    raise OSError("Nenhuma fonte TrueType encontrada (instale arial ou dejavu).")


def nova_folha(fundo=(255, 255, 255)):
    img = Image.new("RGB", (LARGURA, ALTURA), fundo)
    return img, ImageDraw.Draw(img)


def texto(d, xy, s, tam=26, negrito=False, cor=(20, 20, 20)):
    d.text(xy, s, font=fonte(tam, negrito), fill=cor)


def linhas(d, x, y, itens, tam=26, passo=38, negrito=False, cor=(20, 20, 20)):
    """Escreve várias linhas e devolve o y seguinte."""
    for s in itens:
        if s:
            texto(d, (x, y), s, tam, negrito, cor)
            y += passo
    return y


def codigo_barras(d, x, y, w, h, rng: random.Random):
    """Código de barras falso (barras aleatórias, não decodificável)."""
    pos = x
    while pos < x + w:
        larg = rng.choice([2, 3, 4, 6])
        if rng.random() < 0.55:
            d.rectangle([pos, y, pos + larg, y + h], fill=(0, 0, 0))
        pos += larg + 2


def tabela(d, x, y, colunas, linhas_, tam=24, altura=44, cor_cab=(225, 225, 225)):
    """colunas = [(titulo, largura)], linhas_ = [[str,...]]."""
    total = sum(w for _, w in colunas)
    d.rectangle([x, y, x + total, y + altura], fill=cor_cab, outline=(120, 120, 120))
    cx = x
    for titulo, w in colunas:
        texto(d, (cx + 8, y + 8), titulo, tam, True)
        cx += w
    y += altura
    for lin in linhas_:
        cx = x
        d.rectangle([x, y, x + total, y + altura], outline=(160, 160, 160))
        for (_, w), cel in zip(colunas, lin):
            texto(d, (cx + 8, y + 8), cel, tam)
            cx += w
        y += altura
    return y


def rodape_ficticio(d):
    texto(d, (60, ALTURA - 60), "DOCUMENTO SINTÉTICO FICTÍCIO - SEM VALIDADE - DADOS NÃO REAIS",
          20, False, (110, 110, 110))
