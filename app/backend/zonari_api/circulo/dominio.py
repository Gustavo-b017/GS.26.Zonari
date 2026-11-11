"""Regras puras do círculo: código de convite, validade e entrada. Sem FastAPI nem SQLAlchemy."""
import secrets
from datetime import datetime, timedelta

ALFABETO = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # sem 0, O, 1, I, L (ambíguos ao ler/digitar)
CODIGO_TAMANHO = 6
VALIDADE = timedelta(hours=48)


class CodigoInvalido(Exception):
    """Código inexistente, expirado ou já usado."""


class ConviteProprio(Exception):
    pass


class JaMembro(Exception):
    pass


class NaoMembro(Exception):
    pass


def gerar_codigo() -> str:
    return "".join(secrets.choice(ALFABETO) for _ in range(CODIGO_TAMANHO))


def normalizar_codigo(valor: str) -> str:
    return valor.strip().upper()


def expira_em(criado_em: datetime) -> datetime:
    return criado_em + VALIDADE


def convite_valido(expira: datetime, agora: datetime) -> bool:
    return agora < expira


def validar_entrada(dono_id: int, usuario_id: int, ja_membro: bool) -> None:
    if dono_id == usuario_id:
        raise ConviteProprio()
    if ja_membro:
        raise JaMembro()
