"""Configuração por variáveis de ambiente. Nunca loga o valor de segredos.

Fail-closed: sem ZONARI_AMBIENTE vale produção. Dev/teste só com valor explícito.
"""
import logging
import os
import secrets
from pathlib import Path

log = logging.getLogger("zonari")

RAIZ = Path(__file__).resolve().parents[3]  # app/

AMBIENTE = os.getenv("ZONARI_AMBIENTE", "producao").lower()
PRODUCAO = AMBIENTE not in ("dev", "teste")
JWT_EXPIRA_H = int(os.getenv("JWT_EXPIRA_H", "24"))
FRONTEND_DIST = Path(os.getenv("FRONTEND_DIST", RAIZ / "frontend" / "dist"))

_url = os.getenv("DATABASE_URL", "")
if not _url:
    if PRODUCAO:
        raise RuntimeError("DATABASE_URL é obrigatório quando não é ZONARI_AMBIENTE=dev/teste.")
    _url = "sqlite:///./zonari.db"
DATABASE_URL = _url

_segredo = os.getenv("JWT_SECRET", "")
if PRODUCAO:
    if len(_segredo) < 32:
        raise RuntimeError("JWT_SECRET é obrigatório (mínimo 32 caracteres) em produção.")
elif not _segredo:
    _segredo = secrets.token_urlsafe(32)
    log.warning("JWT_SECRET não definido: segredo aleatório gerado (tokens invalidam ao reiniciar).")
JWT_SECRET = _segredo
