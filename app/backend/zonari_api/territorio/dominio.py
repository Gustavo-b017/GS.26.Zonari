"""Regras puras de território: score por hexágono, nível de atenção e validação de h3. Sem FastAPI nem SQLAlchemy."""
import re

PESO_CONFIRMACAO = 0.08
LIMITE_MODERADO = 0.5
LIMITE_ELEVADO = 0.9
VIZINHOS_MINIMOS = 3
_H3 = re.compile(r"[0-9a-f]{15}")


def score(score_base: float, confirmados: int) -> float:
    """Base da gold + 0,08 por ponto confirmado e ativo, limitado a 1. Arredondado em 4 casas."""
    return round(min(1.0, score_base + PESO_CONFIRMACAO * confirmados), 4)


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
        "bos_90d": int(linha["bos_90d"]),
        "bos_furto": int(linha["bos_furto"]),
        "bos_roubo": int(linha["bos_roubo"]),
        "bos_contra_pessoa": int(linha["bos_contra_pessoa"]),
        "bos_outros": int(linha["bos_outros"]),
        "total_relatos": int(linha["total_relatos"]),
        "bairro": linha["bairro"].strip() or None,
    }
