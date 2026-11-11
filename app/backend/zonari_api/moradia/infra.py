"""Modelo SQLAlchemy da tabela casas e adaptador da Visão (OCR de comprovante + geocodificação).

A Visão é importada sob demanda: Tesseract só é exigido ao chamar `ler_comprovante`. A foto é decodificada em
memória e descartada pelo código deste módulo; nunca é logada. (O Starlette pode spoolar o upload em arquivo
temporário acima de 1 MB, apagado ao fim da requisição.)
"""
import base64
import os
import struct
import sys
from datetime import datetime
from pathlib import Path

from sqlalchemy import DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from zonari_api.compartilhado.db import Base, agora
from zonari_api.moradia import dominio

# infra.py -> moradia -> zonari_api -> backend -> app -> raiz do repo
_VISAO_PADRAO = Path(__file__).resolve().parents[4] / "Entregaveis" / "Visão.Computacional"
LIMITE_MEGAPIXELS = 25_000_000
_SOF_JPEG = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}  # sem C4, C8, CC


class Casa(Base):
    __tablename__ = "casas"

    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), primary_key=True)
    lat: Mapped[float] = mapped_column(Float)
    lng: Mapped[float] = mapped_column(Float)
    h3: Mapped[str] = mapped_column(String(20))
    origem: Mapped[str] = mapped_column(String(24))
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=agora)


def _preparar_visao() -> None:
    caminho = os.environ.get("VISAO_PATH") or str(_VISAO_PADRAO)
    if caminho not in sys.path:
        sys.path.append(caminho)  # append (não insert): não sombreia pacotes do backend


class ImagemGrandeEmPixels(Exception):
    """Mais de LIMITE_MEGAPIXELS: recusada antes do decode completo."""


def _dimensoes(dados: bytes) -> tuple[int, int] | None:
    """(largura, altura) lidas do cabeçalho de PNG ou JPEG, sem decodificar. None se não for PNG/JPEG válido."""
    if dados[:8] == b"\x89PNG\r\n\x1a\n" and dados[12:16] == b"IHDR" and len(dados) >= 24:
        largura, altura = struct.unpack(">II", dados[16:24])
        return largura, altura
    if dados[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 4 <= len(dados):
        if dados[i] != 0xFF:
            return None
        marcador = dados[i + 1]
        if marcador == 0xFF:  # bytes de preenchimento
            i += 1
            continue
        if marcador in (0x01, 0xD8) or 0xD0 <= marcador <= 0xD7:  # marcadores sem tamanho
            i += 2
            continue
        if marcador in _SOF_JPEG:
            if i + 9 > len(dados):
                return None
            altura, largura = struct.unpack(">HH", dados[i + 5:i + 9])
            return largura, altura
        (tamanho,) = struct.unpack(">H", dados[i + 2:i + 4])
        i += 2 + tamanho
    return None


def ler_comprovante(dados: bytes) -> dict:
    """Saída de /comprovantes/ocr da Visão (sem bbox, intermediários e texto bruto), mais revisão.
    Levanta dominio.ImagemGrande (bytes), ImagemGrandeEmPixels, dominio.ImagemInvalida (sem cabeçalho PNG/JPEG)."""
    if len(dados) > dominio.LIMITE_IMAGEM_BYTES:
        raise dominio.ImagemGrande()
    dimensoes = _dimensoes(dados)
    if dimensoes is None:
        raise dominio.ImagemInvalida()
    if dimensoes[0] * dimensoes[1] > LIMITE_MEGAPIXELS:
        raise ImagemGrandeEmPixels()
    _preparar_visao()
    import cv2
    import numpy as np

    img = cv2.imdecode(np.frombuffer(dados, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise dominio.ImagemInvalida()
    from pipeline.executar import processar

    r = processar(img)
    _, jpg = cv2.imencode(".jpg", r.pop("imagem_corrigida"), [cv2.IMWRITE_JPEG_QUALITY, 80])
    for chave in ("bbox_endereco", "intermediarios", "texto_bruto"):
        r.pop(chave)
    r["imagem_corrigida_base64"] = base64.b64encode(jpg.tobytes()).decode()
    r["revisao_reforcada"], r["aviso"] = dominio.revisao(r["endereco_titular"], r["confianca_endereco"])
    return r


def validar_endereco(campos: dict) -> tuple[dict, list[str]]:
    """(campos normalizados, erros). Erros vazios = válido; CEP vira 00000-000."""
    _preparar_visao()
    from pipeline.validar import normalizar_cep, validar

    campos = {**campos, "uf": campos["uf"].strip().upper()}
    erros = validar(campos)
    if not erros:
        campos["cep"] = normalizar_cep(campos["cep"])
    return campos, erros


def localizar(endereco: dict) -> dict | None:
    """Geocodifica pela Visão: {lat, lng, fonte, nivel, logradouro_canonico} ou None."""
    _preparar_visao()
    from geo.geocodificar import geocodificar

    return geocodificar(endereco)
