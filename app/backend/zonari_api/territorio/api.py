"""Rotas públicas de território. Só traduz HTTP <-> aplicacao."""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from sqlalchemy.orm import Session

from zonari_api.compartilhado.db import get_db
from zonari_api.compartilhado.seguranca import ler_token
from zonari_api.territorio import aplicacao, dominio

router = APIRouter(prefix="/api/hexagonos", tags=["territorio"])
_bearer = HTTPBearer(auto_error=False)


class HexagonoResumoOut(BaseModel):
    h3: str
    score: float
    nivel: str
    bos_90d: int
    pontos_ativos: int
    estimado: bool


class BosCategoriaOut(BaseModel):
    furto: int
    roubo: int
    contra_pessoa: int
    outros: int


class HexagonoDetalheOut(BaseModel):
    h3: str
    score: float
    nivel: str
    bos_90d: int
    bos_por_categoria: BosCategoriaOut
    bairro: str | None
    pontos: list[dict]
    estimado: bool


def _usuario_opcional(cred: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> int | None:
    """Rota pública: token ausente ou inválido não é erro, só deixa de marcar meu/ja_confirmei."""
    if cred is None:
        return None
    principal = ler_token(cred.credentials)
    return principal.usuario_id if principal else None


@router.get("", response_model=list[HexagonoResumoOut])
def listar(db: Session = Depends(get_db)):
    return aplicacao.listar(db)


@router.get("/{h3}", response_model=HexagonoDetalheOut)
def detalhe(h3: str, db: Session = Depends(get_db), usuario_id: int | None = Depends(_usuario_opcional)):
    try:
        h3_valido = dominio.validar_h3(h3)
    except ValueError as erro:
        raise HTTPException(422, str(erro))
    try:
        return aplicacao.detalhe(db, h3_valido, usuario_id)
    except aplicacao.HexagonoNaoEncontrado:
        raise HTTPException(404, "Hexágono não encontrado.")
