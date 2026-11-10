"""Normalização de texto compartilhada (sem acento, caixa alta; preserva o comprimento da string)."""
import re
import unicodedata


def sem_acento(s: str) -> str:
    """Remove acentos caractere a caractere (len(saida) == len(entrada), então índices se mantêm)."""
    return "".join(unicodedata.normalize("NFD", c)[0] for c in s)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", sem_acento(s).upper()).strip()
