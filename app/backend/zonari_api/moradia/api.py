"""Rotas da casa do morador e DTOs. Só traduz HTTP <-> aplicacao."""
from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator
from sqlalchemy.orm import Session

from zonari_api.compartilhado.db import get_db
from zonari_api.compartilhado.seguranca import Principal, usuario_atual
from zonari_api.moradia import aplicacao, dominio
from zonari_api.moradia.infra import ImagemGrandeEmPixels  # aplicacao repassa; api só traduz o erro para HTTP

router = APIRouter(prefix="/api/casa", tags=["moradia"])


class EnderecoIn(BaseModel):
    logradouro: str
    numero: str
    complemento: str = ""
    bairro: str = ""
    cidade: str
    uf: str
    cep: str


class ConfirmarIn(BaseModel):
    endereco: EnderecoIn
    origem: str = "ocr_confirmado"

    @field_validator("origem")
    @classmethod
    def _origem(cls, v: str) -> str:
        return dominio.validar_origem(v, dominio.ORIGENS_CONFIRMAR)


class ManualIn(BaseModel):
    lat: float
    lng: float


class CasaOut(BaseModel):
    """Formato `casa` do CONTRATO.md."""

    lat: float
    lng: float
    h3: str
    nivel: str
    score: float
    origem: str


def _erro(codigo: str, erros: list[str]) -> JSONResponse:
    return JSONResponse({"codigo": codigo, "erros": erros}, status_code=422)


@router.post("/ocr", dependencies=[Depends(usuario_atual)])
def ocr(imagem: UploadFile = File(...)):
    try:
        return aplicacao.ler_comprovante(imagem.file.read(dominio.LIMITE_IMAGEM_BYTES + 1))
    except dominio.ImagemGrande:
        raise HTTPException(413, "imagem maior que 10 MB")
    except ImagemGrandeEmPixels:
        raise HTTPException(422, "Imagem grande demais (máx. 25 MP)")
    except dominio.ImagemInvalida:
        raise HTTPException(422, "arquivo não é uma imagem válida (use JPG ou PNG)")


@router.post("/confirmar", response_model=CasaOut)
def confirmar(body: ConfirmarIn, db: Session = Depends(get_db), principal: Principal = Depends(usuario_atual)):
    try:
        return aplicacao.confirmar_endereco(db, principal.usuario_id, body.endereco.model_dump(), body.origem)
    except aplicacao.EnderecoInvalido as e:
        return _erro("endereco_invalido", e.erros)
    except aplicacao.EnderecoNaoLocalizado as e:
        return _erro("endereco_nao_localizado", e.erros)


@router.post("/manual", response_model=CasaOut)
def manual(body: ManualIn, db: Session = Depends(get_db), principal: Principal = Depends(usuario_atual)):
    try:
        return aplicacao.definir_manual(db, principal.usuario_id, body.lat, body.lng)
    except dominio.CoordenadaForaDeSP as e:
        return _erro("coordenada_fora_de_sp", [str(e)])


@router.get("", response_model=CasaOut)
def obter(db: Session = Depends(get_db), principal: Principal = Depends(usuario_atual)):
    casa = aplicacao.obter_casa(db, principal.usuario_id)
    if casa is None:
        raise HTTPException(404, "Casa não cadastrada.")
    return casa


@router.delete("", status_code=204, response_class=Response)
def excluir(db: Session = Depends(get_db), principal: Principal = Depends(usuario_atual)):
    aplicacao.excluir_casa(db, principal.usuario_id)
    return Response(status_code=204)
