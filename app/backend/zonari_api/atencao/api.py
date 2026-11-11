"""Rotas de pontos de atenção e DTOs. Só traduz HTTP <-> aplicacao."""
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from sqlalchemy.orm import Session

from zonari_api.atencao import aplicacao, dominio
from zonari_api.compartilhado.db import get_db
from zonari_api.compartilhado.seguranca import Principal, exigir_operador, ler_token, usuario_atual
from zonari_api.compartilhado.tempo import DataUTC

router = APIRouter(prefix="/api/pontos", tags=["atencao"])
_bearer_opcional = HTTPBearer(auto_error=False)


class CriarPontoIn(BaseModel):
    tipo: str
    descricao: str | None = None
    lat: float
    lng: float


class PontoOut(BaseModel):
    id: int
    tipo: str
    descricao: str | None
    lat: float
    lng: float
    h3: str
    confirmacoes: int
    confirmado: bool
    gravidade: str
    criado_em: DataUTC
    expira_em: DataUTC
    meu: bool
    ja_confirmei: bool


class PontoCriadoOut(PontoOut):
    agrupado: bool


def _usuario_opcional(cred: HTTPAuthorizationCredentials | None = Depends(_bearer_opcional)) -> int | None:
    """Sem token ou token inválido = anônimo (meu/ja_confirmei false)."""
    if cred is None:
        return None
    principal = ler_token(cred.credentials)
    return principal.usuario_id if principal else None


@router.get("", response_model=list[PontoOut])
def listar(bbox: str = Query(...), usuario_id: int | None = Depends(_usuario_opcional), db: Session = Depends(get_db)):
    try:
        caixa = dominio.interpretar_bbox(bbox)
    except ValueError as e:
        raise HTTPException(422, str(e))
    return aplicacao.listar_bbox(db, caixa, usuario_id)


@router.post("", status_code=201, response_model=PontoCriadoOut)
def criar(
    body: CriarPontoIn,
    response: Response,
    principal: Principal = Depends(usuario_atual),
    db: Session = Depends(get_db),
):
    try:
        resultado = aplicacao.criar(db, principal.usuario_id, body.tipo, body.descricao, body.lat, body.lng)
    except ValueError as e:
        raise HTTPException(422, str(e))
    except aplicacao.ConfirmacaoRecusada as e:
        raise HTTPException(409, str(e))
    if resultado["agrupado"]:
        response.status_code = 200
    return resultado


@router.post("/{ponto_id}/confirmar", response_model=PontoOut)
def confirmar(ponto_id: int, principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    try:
        return aplicacao.confirmar(db, ponto_id, principal.usuario_id)
    except aplicacao.PontoNaoEncontrado:
        raise HTTPException(404, "Ponto não encontrado.")
    except aplicacao.ConfirmacaoRecusada as e:
        raise HTTPException(409, str(e))


@router.post("/{ponto_id}/ocultar", response_model=PontoOut)
def ocultar(ponto_id: int, principal: Principal = Depends(exigir_operador), db: Session = Depends(get_db)):
    try:
        return aplicacao.ocultar(db, ponto_id, principal.usuario_id)
    except aplicacao.PontoNaoEncontrado:
        raise HTTPException(404, "Ponto não encontrado.")
