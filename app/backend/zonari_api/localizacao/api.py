"""Rotas da localização ao vivo e DTOs. Só traduz HTTP <-> aplicacao."""
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from zonari_api.compartilhado import limite
from zonari_api.compartilhado.db import get_db
from zonari_api.compartilhado.seguranca import Principal, usuario_atual
from zonari_api.compartilhado.tempo import DataUTC
from zonari_api.localizacao import aplicacao
from zonari_api.localizacao.dominio import MAX_MEMBROS

router = APIRouter(prefix="/api/localizacao", tags=["localizacao"])


class CompartilhamentoIn(BaseModel):
    membro_ids: list[int] = Field(max_length=MAX_MEMBROS)


class CompartilhamentoOut(BaseModel):
    membro_ids: list[int]


class PosicaoIn(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)


class MembroAoVivoOut(BaseModel):
    usuario_id: int
    nome: str
    lat: float
    lng: float
    atualizada_em: DataUTC


@router.get("/compartilhamento", response_model=CompartilhamentoOut)
def obter_compartilhamento(principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    return {"membro_ids": aplicacao.com_quem_compartilho(db, principal.usuario_id)}


@router.put("/compartilhamento", response_model=CompartilhamentoOut)
def definir_compartilhamento(body: CompartilhamentoIn, principal: Principal = Depends(usuario_atual),
                             db: Session = Depends(get_db)):
    try:
        return {"membro_ids": aplicacao.definir_compartilhamento(db, principal.usuario_id, body.membro_ids)}
    except aplicacao.ForaDoCirculo:
        raise HTTPException(422, "Só é possível compartilhar com membros do seu círculo.")


@router.put("/posicao", status_code=204, response_class=Response)
def enviar_posicao(body: PosicaoIn, principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    limite.checar(f"localizacao-posicao:{principal.usuario_id}", 20, 60)
    try:
        aplicacao.atualizar_posicao(db, principal.usuario_id, body.lat, body.lng)
    except aplicacao.SemCompartilhamento:
        raise HTTPException(409, "Ative o compartilhamento com alguém do círculo antes de enviar a posição.")
    return Response(status_code=204)


@router.get("/membros", response_model=list[MembroAoVivoOut])
def membros(principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    return aplicacao.membros_ao_vivo(db, principal.usuario_id)
