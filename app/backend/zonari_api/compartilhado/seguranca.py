"""Senha (bcrypt), JWT HS256 e dependências de autenticação/papel.

usuario_atual confere no banco que o usuário existe e usa o papel do banco.
O papel no token só existe para ler_token (compatibilidade), nunca decide permissão em rota.
"""
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import text
from sqlalchemy.orm import Session

from zonari_api.compartilhado.config import JWT_EXPIRA_H, JWT_SECRET
from zonari_api.compartilhado.db import get_db

ALGORITMO = "HS256"
_bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Principal:
    usuario_id: int
    papel: str


def hash_senha(senha: str) -> str:
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()


def verificar_senha(senha: str, senha_hash: str) -> bool:
    return bcrypt.checkpw(senha.encode(), senha_hash.encode())


def criar_token(usuario_id: int, papel: str) -> str:
    agora = datetime.now(UTC)
    payload = {
        "sub": str(usuario_id),
        "papel": papel,
        "iat": agora,
        "exp": agora + timedelta(hours=JWT_EXPIRA_H),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITMO)


def ler_token(token: str) -> Principal | None:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITMO], options={"require": ["exp", "sub", "iat"]})
        return Principal(usuario_id=int(payload["sub"]), papel=str(payload["papel"]))
    except (jwt.PyJWTError, KeyError, ValueError, TypeError):
        return None


def _nao_autenticado(detalhe: str = "Não autenticado.") -> HTTPException:
    return HTTPException(401, detalhe, headers={"WWW-Authenticate": "Bearer"})


def usuario_atual(
    cred: HTTPAuthorizationCredentials | None = Depends(_bearer), db: Session = Depends(get_db)
) -> Principal:
    if cred is None:
        raise _nao_autenticado()
    principal = ler_token(cred.credentials)
    if principal is None:
        raise _nao_autenticado("Token inválido ou expirado.")
    # Papel lido do banco a cada requisição: rebaixamento vale na hora; usuário apagado vira 401.
    papel = db.execute(text("SELECT papel FROM usuarios WHERE id = :id"), {"id": principal.usuario_id}).scalar_one_or_none()
    if papel is None:
        raise _nao_autenticado("Token inválido ou expirado.")
    return replace(principal, papel=papel)


def exigir_operador(principal: Principal = Depends(usuario_atual)) -> Principal:
    if principal.papel != "operador":
        raise HTTPException(403, "Apenas operadores podem fazer isso.")
    return principal
