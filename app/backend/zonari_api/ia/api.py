"""Rotas da IA (só moradores logados). Só traduz HTTP <-> aplicacao."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from zonari_api.compartilhado import limite
from zonari_api.compartilhado.db import get_db
from zonari_api.compartilhado.seguranca import Principal, usuario_atual
from zonari_api.compartilhado.tempo import DataUTC
from zonari_api.ia import aplicacao
from zonari_api.territorio import dominio as territorio_dominio

router = APIRouter(prefix="/api/ia", tags=["ia"])
MSG_INDISPONIVEL = "O assistente de IA está indisponível no momento."


class AvisoOut(BaseModel):
    resumo: str
    nivel: Literal["baixo", "moderado", "elevado"]
    categorias: list[str]
    recomendacoes: list[str]


class AvisoRespostaOut(BaseModel):
    estado: Literal["publicado", "indisponivel", "sem_dados"]
    aviso: AvisoOut | None
    gerado_em: DataUTC | None


class PerguntaIn(BaseModel):
    pergunta: str


class RespostaOut(BaseModel):
    resposta: str
    fontes: list[str]
    confianca: Literal["alta", "media", "baixa"]
    fora_do_escopo: bool


@router.get("/avisos/{h3}", response_model=AvisoRespostaOut)
def aviso(h3: str, principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    limite.checar(f"ia-aviso:{principal.usuario_id}", 60, 3600)
    try:
        h3_valido = territorio_dominio.validar_h3(h3)
    except ValueError as erro:
        raise HTTPException(422, str(erro))
    try:
        return aplicacao.aviso_do_hexagono(db, h3_valido)
    except aplicacao.HexagonoNaoEncontrado:
        raise HTTPException(404, "Hexágono não encontrado.")
    except aplicacao.IAIndisponivel:
        raise HTTPException(503, MSG_INDISPONIVEL)


@router.post("/chat", response_model=RespostaOut)
def chat(body: PerguntaIn, principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    limite.checar(f"ia-chat:{principal.usuario_id}", 20, 900)
    try:
        return aplicacao.perguntar(db, body.pergunta)
    except ValueError as erro:
        raise HTTPException(422, str(erro))
    except aplicacao.IAIndisponivel:
        raise HTTPException(503, MSG_INDISPONIVEL)
