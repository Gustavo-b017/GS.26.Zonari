"""Casos de uso da casa do morador. Recebem a Session; a Visão só é chamada pelo adaptador de infra.

Nível da casa vem de territorio.aplicacao.score_de (import dentro da função: evita ciclo entre contextos).
"""
from sqlalchemy import delete
from sqlalchemy.orm import Session

from zonari_api.compartilhado.geo import celula
from zonari_api.moradia import dominio, infra
from zonari_api.moradia.infra import Casa

MSG_NAO_LOCALIZADO = "Não foi possível localizar o endereço. Confira logradouro e CEP."


class EnderecoInvalido(Exception):
    def __init__(self, erros: list[str]):
        self.erros = erros


class EnderecoNaoLocalizado(Exception):
    def __init__(self, erros: list[str]):
        self.erros = erros


def ler_comprovante(dados: bytes) -> dict:
    return infra.ler_comprovante(dados)


def confirmar_endereco(db: Session, usuario_id: int, endereco: dict, origem: str) -> dict:
    campos, erros = infra.validar_endereco(endereco)
    if erros:
        raise EnderecoInvalido(erros)
    geo = infra.localizar(campos)
    if geo is None or not dominio.dentro_de_sp(geo["lat"], geo["lng"]):
        raise EnderecoNaoLocalizado([MSG_NAO_LOCALIZADO])
    return _saida(db, _gravar(db, usuario_id, geo["lat"], geo["lng"], origem))


def definir_manual(db: Session, usuario_id: int, lat: float, lng: float) -> dict:
    dominio.validar_coordenada(lat, lng)
    return _saida(db, _gravar(db, usuario_id, lat, lng, dominio.ORIGEM_MANUAL))


def obter_casa(db: Session, usuario_id: int) -> dict | None:
    casa = db.get(Casa, usuario_id)
    return None if casa is None else _saida(db, casa)


def tem_casa(db: Session, usuario_id: int) -> bool:
    return db.get(Casa, usuario_id) is not None


def nivel_da_casa(db: Session, usuario_id: int) -> str | None:
    casa = db.get(Casa, usuario_id)
    return None if casa is None else _score(db, casa.h3)[1]


def _score(db: Session, h3: str) -> tuple[float, str]:
    from zonari_api.territorio.aplicacao import score_de

    return score_de(db, h3)


def _gravar(db: Session, usuario_id: int, lat: float, lng: float, origem: str) -> Casa:
    casa = db.get(Casa, usuario_id)
    if casa is None:
        casa = Casa(usuario_id=usuario_id)
    casa.lat, casa.lng, casa.h3, casa.origem = lat, lng, celula(lat, lng), origem
    db.add(casa)
    db.commit()
    return casa


def _saida(db: Session, casa: Casa) -> dict:
    score, nivel = _score(db, casa.h3)
    return {"lat": casa.lat, "lng": casa.lng, "h3": casa.h3, "nivel": nivel, "score": score, "origem": casa.origem}


def excluir_casa(db: Session, usuario_id: int, commit: bool = True) -> bool:
    """Apaga a casa (lat/lng/h3). False se não havia. `commit=False` quando a exclusão de conta commita no fim."""
    apagou = db.execute(delete(Casa).where(Casa.usuario_id == usuario_id)).rowcount > 0
    if commit:
        db.commit()
    return apagou
