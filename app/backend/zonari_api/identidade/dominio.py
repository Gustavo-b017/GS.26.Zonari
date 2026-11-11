"""Regras puras de identidade: e-mail, nome, senha e papéis. Sem FastAPI nem SQLAlchemy."""
import re

PAPEIS = ("morador", "operador")
PAPEL_PADRAO = "morador"
NOME_MAX = 120
SENHA_MIN = 8
SENHA_MAX_BYTES = 72  # limite do bcrypt; acima disso o hash falha
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalizar_email(valor: str) -> str:
    email = valor.strip().lower()
    if len(email) > 254 or not _EMAIL.match(email):
        raise ValueError("E-mail inválido.")
    return email


def validar_nome(valor: str) -> str:
    nome = valor.strip()
    if not nome or len(nome) > NOME_MAX:
        raise ValueError(f"O nome deve ter de 1 a {NOME_MAX} caracteres.")
    return nome


def validar_senha(valor: str, novo: bool = True) -> str:
    """novo=False (login) só checa o limite de bytes; o mínimo vale para cadastro."""
    if novo and len(valor) < SENHA_MIN:
        raise ValueError(f"A senha precisa ter pelo menos {SENHA_MIN} caracteres.")
    if len(valor.encode()) > SENHA_MAX_BYTES:
        raise ValueError(f"A senha passa de {SENHA_MAX_BYTES} bytes.")
    return valor


def validar_papel(valor: str) -> str:
    if valor not in PAPEIS:
        raise ValueError("Papel inválido.")
    return valor
