"""Rotas de identidade e DTOs. Só traduz HTTP <-> aplicacao."""
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, field_validator
from sqlalchemy.orm import Session

from zonari_api.compartilhado import limite
from zonari_api.compartilhado.db import get_db
from zonari_api.compartilhado.seguranca import Principal, criar_token, usuario_atual
from zonari_api.identidade import aplicacao, dominio
from zonari_api.identidade.infra import Usuario

router = APIRouter(tags=["identidade"])


class RegistrarIn(BaseModel):
    nome: str
    email: str
    senha: str

    @field_validator("nome")
    @classmethod
    def _nome(cls, v: str) -> str:
        return dominio.validar_nome(v)

    @field_validator("email")
    @classmethod
    def _email(cls, v: str) -> str:
        return dominio.normalizar_email(v)

    @field_validator("senha")
    @classmethod
    def _senha(cls, v: str) -> str:
        return dominio.validar_senha(v)


class LoginIn(BaseModel):
    email: str
    senha: str

    @field_validator("email")
    @classmethod
    def _email(cls, v: str) -> str:
        email = v.strip().lower()
        if len(email) > 254:  # mesmo limite de dominio.normalizar_email
            raise ValueError("E-mail inválido.")
        return email

    @field_validator("senha")
    @classmethod
    def _senha(cls, v: str) -> str:
        return dominio.validar_senha(v, novo=False)


class UsuarioOut(BaseModel):
    id: int
    nome: str
    email: str
    papel: str
    tem_casa: bool


class TokenOut(BaseModel):
    token: str
    usuario: UsuarioOut


def _ip(request: Request) -> str:
    # Com uvicorn --proxy-headers --forwarded-allow-ips=* (app/CONTRATO.md, Deploy), é o IP real do cliente.
    return request.client.host if request.client else "desconhecido"


def _saida(usuario: Usuario, db: Session) -> UsuarioOut:
    return UsuarioOut(
        id=usuario.id,
        nome=usuario.nome,
        email=usuario.email,
        papel=usuario.papel,
        tem_casa=aplicacao.tem_casa(db, usuario.id),
    )


@router.post("/api/auth/registrar", status_code=201, response_model=TokenOut)
def registrar(body: RegistrarIn, request: Request, db: Session = Depends(get_db)):
    limite.checar(f"registrar-ip:{_ip(request)}", 5, 3600)
    try:
        usuario = aplicacao.registrar(db, body.nome, body.email, body.senha)
    except aplicacao.EmailJaUsado:
        raise HTTPException(409, "E-mail já cadastrado.")
    return {"token": criar_token(usuario.id, usuario.papel), "usuario": _saida(usuario, db)}


@router.post("/api/auth/login", response_model=TokenOut)
def login(body: LoginIn, request: Request, db: Session = Depends(get_db)):
    ip = _ip(request)
    limite.checar(f"login-ip:{ip}", 10, 900)  # IP conta toda tentativa
    # e-mail + IP conta só falha: sucesso não bloqueia a vítima, e outro IP não herda o bloqueio
    chave_email = f"login-email:{body.email}|{ip}"
    limite.checar(chave_email, 5, 900, contar=False)
    try:
        usuario = aplicacao.autenticar(db, body.email, body.senha)
    except aplicacao.CredenciaisInvalidas:
        limite.registrar(chave_email)
        raise HTTPException(401, "E-mail ou senha inválidos.")
    return {"token": criar_token(usuario.id, usuario.papel), "usuario": _saida(usuario, db)}


@router.get("/api/me", response_model=UsuarioOut)
def me(principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    usuario = aplicacao.obter(db, principal.usuario_id)
    if usuario is None:
        raise HTTPException(401, "Token inválido ou expirado.", headers={"WWW-Authenticate": "Bearer"})
    return _saida(usuario, db)


class ResumoOut(BaseModel):
    relatos: int
    confirmacoes: int
    membros_circulo: int


@router.get("/api/me/resumo", response_model=ResumoOut)
def resumo(principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    return aplicacao.resumo(db, principal.usuario_id)


class ExcluirContaIn(BaseModel):
    senha: str

    @field_validator("senha")
    @classmethod
    def _senha(cls, v: str) -> str:
        return dominio.validar_senha(v, novo=False)


@router.delete("/api/me", status_code=204, response_class=Response)
def excluir_conta(body: ExcluirContaIn, principal: Principal = Depends(usuario_atual), db: Session = Depends(get_db)):
    # Senha errada = 403 (não 401: o front trata 401 como sessão expirada). Só falhas contam, como no login.
    chave = f"excluir-conta:{principal.usuario_id}"
    limite.checar(chave, 5, 900, contar=False)
    try:
        aplicacao.excluir_conta(db, principal.usuario_id, body.senha)
    except aplicacao.CredenciaisInvalidas:
        limite.registrar(chave)
        raise HTTPException(403, "Senha incorreta.")
    return Response(status_code=204)
