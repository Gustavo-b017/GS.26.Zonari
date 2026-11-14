"""Casos de uso da localização ao vivo. Círculo e identidade só pela aplicacao deles."""
from sqlalchemy import and_, delete, or_, select
from sqlalchemy.orm import Session

from zonari_api.circulo import aplicacao as circulo
from zonari_api.compartilhado.db import agora
from zonari_api.identidade import aplicacao as identidade
from zonari_api.localizacao import dominio
from zonari_api.localizacao.dominio import ForaDoCirculo, SemCompartilhamento  # noqa: F401 (api usa aplicacao.X)
from zonari_api.localizacao.infra import CompartilhamentoPosicao as Comp
from zonari_api.localizacao.infra import PosicaoAoVivo


def com_quem_compartilho(db: Session, usuario_id: int) -> list[int]:
    return list(db.scalars(select(Comp.membro_id).where(Comp.usuario_id == usuario_id).order_by(Comp.membro_id)))


def definir_compartilhamento(db: Session, usuario_id: int, membro_ids: list[int]) -> list[int]:
    ids = set(membro_ids)
    dominio.validar_destinatarios(ids, circulo.membro_ids(db, usuario_id))
    db.execute(delete(Comp).where(Comp.usuario_id == usuario_id))
    db.add_all(Comp(usuario_id=usuario_id, membro_id=m) for m in ids)
    if not ids:
        db.execute(delete(PosicaoAoVivo).where(PosicaoAoVivo.usuario_id == usuario_id))
    db.commit()
    return sorted(ids)


def _purgar_vencidas(db: Session) -> None:
    db.execute(delete(PosicaoAoVivo).where(PosicaoAoVivo.atualizada_em < agora() - dominio.TTL))


def atualizar_posicao(db: Session, usuario_id: int, lat: float, lng: float) -> None:
    if not com_quem_compartilho(db, usuario_id):
        raise SemCompartilhamento()
    _purgar_vencidas(db)  # retenção: commit junto com o upsert
    posicao = db.get(PosicaoAoVivo, usuario_id)
    if posicao is None:
        db.add(PosicaoAoVivo(usuario_id=usuario_id, lat=lat, lng=lng, atualizada_em=agora()))
    else:
        posicao.lat, posicao.lng, posicao.atualizada_em = lat, lng, agora()
    db.commit()


def membros_ao_vivo(db: Session, usuario_id: int) -> list[dict]:
    _purgar_vencidas(db)
    db.commit()
    # Só quem autorizou (compartilhamento X -> eu) E ainda é do círculo.
    linhas = db.scalars(
        select(PosicaoAoVivo)
        .join(Comp, and_(Comp.usuario_id == PosicaoAoVivo.usuario_id, Comp.membro_id == usuario_id))
        .where(PosicaoAoVivo.usuario_id.in_(circulo.membro_ids(db, usuario_id)))
        .order_by(PosicaoAoVivo.usuario_id)
    ).all()
    return [
        {"usuario_id": p.usuario_id, "nome": identidade.obter(db, p.usuario_id).nome,
         "lat": p.lat, "lng": p.lng, "atualizada_em": p.atualizada_em}
        for p in linhas
    ]


def esquecer_vinculo(db: Session, a: int, b: int) -> None:
    """Chamado pelo círculo ao remover um vínculo. Não faz commit: quem chama commita."""
    db.execute(delete(Comp).where(or_(and_(Comp.usuario_id == a, Comp.membro_id == b),
                                      and_(Comp.usuario_id == b, Comp.membro_id == a))))
    for uid in (a, b):
        if db.scalar(select(Comp.membro_id).where(Comp.usuario_id == uid).limit(1)) is None:
            db.execute(delete(PosicaoAoVivo).where(PosicaoAoVivo.usuario_id == uid))


def eliminar_do_usuario(db: Session, usuario_id: int) -> None:
    """LGPD: apaga posição e compartilhamentos do usuário (nos dois sentidos); quem ficou sem compartilhar perde a posição. Sem commit."""
    outros = set(db.scalars(select(Comp.membro_id).where(Comp.usuario_id == usuario_id))) | set(
        db.scalars(select(Comp.usuario_id).where(Comp.membro_id == usuario_id)))
    for outro in outros:
        esquecer_vinculo(db, usuario_id, outro)
    db.execute(delete(Comp).where(or_(Comp.usuario_id == usuario_id, Comp.membro_id == usuario_id)))
    db.execute(delete(PosicaoAoVivo).where(PosicaoAoVivo.usuario_id == usuario_id))
