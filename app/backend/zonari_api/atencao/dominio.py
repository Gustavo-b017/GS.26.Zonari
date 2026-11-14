"""Regras puras de atenção: tipos, descrição, local, validade, agrupamento e gravidade. Sem FastAPI nem SQLAlchemy."""
import math
import re
from datetime import datetime, timedelta

TIPOS_PONTO = ("luz_apagada", "rua_deserta", "calcada_ruim", "outro")
DESCRICAO_MAX = 140
VALIDADE = timedelta(days=30)
DISTANCIA_AGRUPA_M = 50.0
# Caixa aproximada do município de São Paulo.
LAT_MIN, LAT_MAX = -24.01, -23.35
LNG_MIN, LNG_MAX = -46.83, -46.36
_RAIO_TERRA_M = 6_371_008.8
_MSG_BBOX = "bbox deve ser minLng,minLat,maxLng,maxLat com min menor que max."
# ponytail: lista de padrões, não é detector completo de PII. Erra para o lado de recusar.
_DADO_PESSOAL = (
    re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"),  # CPF
    re.compile(r"\b(?:\(?\d{2}\)?\s?)?\d{4,5}-?\d{4}\b"),  # telefone
    re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+"),  # e-mail
    re.compile(r"\b[A-Z]{3}-?\d[A-Z0-9]\d{2}\b", re.IGNORECASE),  # placa
    re.compile(r"\b(?:arroba|at)\b.*?(?:\b(?:ponto|dot)\s+com\b|\bcom\.br\b)", re.IGNORECASE),  # e-mail por extenso
    re.compile(r"\b(?:ponto|dot)\s+com\b|[\[(]\s*(?:at|dot|arroba|ponto)\s*[\])]", re.IGNORECASE),  # domínio/[at] ofuscado
    # telefone por extenso: 8+ palavras-dígito seguidas; "nove horas" passa
    re.compile(r"(?:\b(?:zero|um|uma|dois|duas|tr[eê]s|quatro|cinco|seis|sete|oito|nove)\b[\s,.\-]*){8,}", re.IGNORECASE),
)
_SEPARADORES = re.compile(r"[\s.\-/()]")
_SEQUENCIA_DIGITOS = re.compile(r"\d{10,11}")  # telefone (10-11) ou CPF (11) já sem pontuação


def validar_tipo(valor: str) -> str:
    if valor not in TIPOS_PONTO:
        raise ValueError("Tipo de ponto inválido.")
    return valor


def validar_descricao(valor: str | None) -> str | None:
    if valor is None or not valor.strip():
        return None
    texto = valor.strip()
    if len(texto) > DESCRICAO_MAX:
        raise ValueError(f"A descrição passa de {DESCRICAO_MAX} caracteres.")
    if any(padrao.search(texto) for padrao in _DADO_PESSOAL) or _SEQUENCIA_DIGITOS.search(_SEPARADORES.sub("", texto)):
        raise ValueError("A descrição não pode ter CPF, telefone, e-mail ou placa.")
    return texto


def validar_local(lat: float, lng: float) -> None:
    if not (LAT_MIN <= lat <= LAT_MAX and LNG_MIN <= lng <= LNG_MAX):
        raise ValueError("O local precisa estar no município de São Paulo.")


def interpretar_bbox(texto: str) -> tuple[float, float, float, float]:
    """'minLng,minLat,maxLng,maxLat' -> tupla na mesma ordem. ValueError se malformada."""
    partes = texto.split(",")
    if len(partes) != 4:
        raise ValueError(_MSG_BBOX)
    try:
        valores = tuple(float(p) for p in partes)
    except ValueError:
        raise ValueError(_MSG_BBOX)
    min_lng, min_lat, max_lng, max_lat = valores
    if not all(math.isfinite(v) for v in valores) or min_lng >= max_lng or min_lat >= max_lat:
        raise ValueError(_MSG_BBOX)
    return valores


def distancia_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Haversine, em metros."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * _RAIO_TERRA_M * math.asin(math.sqrt(a))


def esta_perto(lat1: float, lng1: float, lat2: float, lng2: float) -> bool:
    return distancia_m(lat1, lng1, lat2, lng2) <= DISTANCIA_AGRUPA_M


def expira_em(criado_em: datetime) -> datetime:
    return criado_em + VALIDADE


def esta_ativo(oculto: bool, expiracao: datetime, agora: datetime) -> bool:
    return not oculto and expiracao > agora


def confirmado(confirmacoes: int) -> bool:
    return confirmacoes >= 1


def gravidade(confirmacoes: int) -> str:
    if confirmacoes == 0:
        return "baixa"
    return "media" if confirmacoes <= 2 else "alta"


def motivo_nao_confirmar(autor_id: int | None, usuario_id: int, ja_confirmou: bool) -> str | None:
    if usuario_id == autor_id:
        return "Você não pode confirmar o próprio ponto."
    if ja_confirmou:
        return "Você já confirmou este ponto."
    return None


def ja_relatou(autor_id: int | None, usuario_id: int, ja_confirmou: bool) -> bool:
    """Relatar algo que já existe perto: autor ou quem já confirmou não reconfirma."""
    return usuario_id == autor_id or ja_confirmou
