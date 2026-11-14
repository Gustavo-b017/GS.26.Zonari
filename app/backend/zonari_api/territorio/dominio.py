"""Regras puras de território: score por hexágono, nível de atenção e validação de h3. Sem FastAPI nem SQLAlchemy."""
import re

from h3 import grid_disk

from zonari_api.moradia.dominio import ORIGENS_OCR

PESO_CONFIRMACAO = 0.08
PESO_MORADOR = 1.5  # ponto confirmado com morador verificado do território vale 0,08 * 1,5 = 0,12 (padrão inicial, ajustável)
RAIO_MORADOR_K = 1  # território do ponto = hexágono + vizinhos (grid_disk k=1)
LIMITE_MODERADO = 0.5
LIMITE_ELEVADO = 0.9
VIZINHOS_MINIMOS = 3
_H3 = re.compile(r"[0-9a-f]{15}")


def score(score_base: float, confirmados: int, com_morador: int = 0) -> float:
    """Base da gold + 0,08 por ponto confirmado e ativo (0,12 se o ponto tem morador verificado), limitado a 1.
    `com_morador` <= `confirmados`: quantos dos pontos confirmados têm morador verificado. Arredondado em 4 casas."""
    com_morador = max(0, min(com_morador, confirmados))
    extra = PESO_CONFIRMACAO * (confirmados - com_morador) + PESO_CONFIRMACAO * PESO_MORADOR * com_morador
    return round(min(1.0, score_base + extra), 4)


def morador_verificado(origem: str | None, casa_h3: str | None, h3_ponto: str) -> bool:
    """Casa com comprovante lido por OCR (origem ocr_*) dentro de grid_disk(h3 do ponto, RAIO_MORADOR_K)."""
    return origem in ORIGENS_OCR and casa_h3 is not None and casa_h3 in grid_disk(h3_ponto, RAIO_MORADOR_K)


def estimar_base(bases_vizinhos: list[float], minimo: int = VIZINHOS_MINIMOS) -> float | None:
    """Base estimada de uma célula sem dados: média das bases dos vizinhos com dados; None se houver menos de `minimo`."""
    if len(bases_vizinhos) < minimo:
        return None
    return sum(bases_vizinhos) / len(bases_vizinhos)


def nivel(score_valor: float) -> str:
    if score_valor < LIMITE_MODERADO:
        return "baixo"
    if score_valor < LIMITE_ELEVADO:
        return "moderado"
    return "elevado"


def validar_h3(valor: str) -> str:
    h3 = valor.strip().lower()
    if not _H3.fullmatch(h3):
        raise ValueError("Hexágono inválido.")
    return h3


def linha_semente(linha: dict[str, str]) -> dict:
    """Uma linha do CSV da semente. nivel_atencao é ignorado: o nível sai do score."""
    return {
        "h3": validar_h3(linha["h3"]),
        "score_base": float(linha["score"]),
        "bos_12m": int(linha["bos_12m"]),
        "bos_furto": int(linha["bos_furto"]),
        "bos_roubo": int(linha["bos_roubo"]),
        "bos_contra_pessoa": int(linha["bos_contra_pessoa"]),
        "bos_outros": int(linha["bos_outros"]),
        "total_relatos": int(linha["total_relatos"]),
        "bairro": linha["bairro"].strip() or None,
    }
