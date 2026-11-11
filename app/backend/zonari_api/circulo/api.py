"""Rotas do círculo e DTOs. Só traduz HTTP <-> aplicacao."""
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel
from sqlalchemy.orm import Session

from zonari_api.circulo import aplicacao
from zonari_api.compartilhado import limite
from zonari_api.compartilhado.db import get_db
from zonari_api.compartilhado.seguranca import Principal, usuario_atual
from zonari_api.compartilhado.tempo import DataUTC

router = APIRouter(prefix="/api/circulo", tags=["circulo"])


class ConviteOut(BaseModel):
    codigo: str
    expira_em: DataUTC


class EntrarIn(BaseModel):
    codigo: str


class MembroOut(BaseModel):
    usuario_id: int
    nome: str
    nivel_casa: str | None
    tem_casa: bool


@router.post("/convite", response_model=ConviteOut)
def gerar_convite(principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    convite = aplicacao.gerar_convite(db, principal.usuario_id)
    return {"codigo": convite.codigo, "expira_em": convite.expira_em}


@router.post("/entrar", response_model=MembroOut)
def entrar(body: EntrarIn, principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    limite.checar(f"circulo-entrar:{principal.usuario_id}", 10, 900)
    try:
        return aplicacao.entrar(db, principal.usuario_id, body.codigo)
    except aplicacao.CodigoInvalido:
        raise HTTPException(404, "Código inválido ou expirado.")
    except aplicacao.ConviteProprio:
        raise HTTPException(409, "Você não pode entrar no próprio círculo.")
    except aplicacao.JaMembro:
        raise HTTPException(409, "Essa pessoa já está no seu círculo.")


@router.get("", response_model=list[MembroOut])
def listar(principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    return aplicacao.listar(db, principal.usuario_id)


@router.delete("/{usuario_id}", status_code=204, response_class=Response)
def remover(usuario_id: int, principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    try:
        aplicacao.remover(db, principal.usuario_id, usuario_id)
    except aplicacao.NaoMembro:
        raise HTTPException(404, "Essa pessoa não está no seu círculo.")
    return Response(status_code=204)
