"""Regras puras da localização ao vivo: validade da posição e conjunto de destinatários. Sem FastAPI nem SQLAlchemy."""
from datetime import datetime, timedelta

TTL = timedelta(seconds=120)
MAX_MEMBROS = 50


class ForaDoCirculo(Exception):
    """Algum id informado não é membro atual do círculo."""


class SemCompartilhamento(Exception):
    """Posição enviada sem nenhum compartilhamento ativo."""


def posicao_vigente(atualizada_em: datetime, agora: datetime) -> bool:
    return atualizada_em >= agora - TTL


def validar_destinatarios(ids: set[int], membros: set[int]) -> None:
    if not ids <= membros:
        raise ForaDoCirculo()
