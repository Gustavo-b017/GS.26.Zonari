"""Casos de uso do círculo. Recebem a Session; leem outros contextos só pela aplicacao deles."""
from sqlalchemy import and_, delete, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from zonari_api.circulo import dominio
from zonari_api.circulo.dominio import CodigoInvalido, ConviteProprio, JaMembro, NaoMembro  # noqa: F401 (api usa aplicacao.X)
from zonari_api.circulo.infra import Convite, MembroCirculo
from zonari_api.compartilhado.db import agora
from zonari_api.identidade import aplicacao as identidade


def gerar_convite(db: Session, usuario_id: int) -> Convite:
    """Colisão de código (PK) faz rollback e tenta de novo; após 3 tentativas, re-levanta IntegrityError."""
    for tentativa in range(3):
        convite = Convite(codigo=dominio.gerar_codigo(), usuario_id=usuario_id, expira_em=dominio.expira_em(agora()))
        db.add(convite)
        try:
            db.commit()
            return convite
        except IntegrityError:
            db.rollback()
            if tentativa == 2:
                raise


def entrar(db: Session, usuario_id: int, codigo: str) -> dict:
    convite = db.get(Convite, dominio.normalizar_codigo(codigo))
    if convite is None or not dominio.convite_valido(convite.expira_em, agora()):
        raise CodigoInvalido()
    dono_id = convite.usuario_id
    ja_membro = db.scalar(
        select(MembroCirculo).where(MembroCirculo.usuario_id == usuario_id, MembroCirculo.membro_id == dono_id)
    ) is not None
    dominio.validar_entrada(dono_id, usuario_id, ja_membro)
    # Consome o código; rowcount evita duas entradas com o mesmo código em corrida.
    if db.execute(delete(Convite).where(Convite.codigo == convite.codigo)).rowcount != 1:
        db.rollback()
        raise CodigoInvalido()
    from zonari_api.localizacao import aplicacao as localizacao  # import dentro da função: evita ciclo entre contextos

    localizacao.esquecer_vinculo(db, usuario_id, dono_id)  # entrar começa sem compartilhamento (apaga órfão de corrida)
    db.add_all([
        MembroCirculo(usuario_id=usuario_id, membro_id=dono_id),
        MembroCirculo(usuario_id=dono_id, membro_id=usuario_id),
    ])
    try:
        db.commit()
    except IntegrityError:
        # Corrida ou vínculo já gravado no sentido inverso: a PK da membresia recusa; o rollback desfaz o consumo do código.
        db.rollback()
        raise JaMembro()
    return _membro(db, dono_id)


def listar(db: Session, usuario_id: int) -> list[dict]:
    ids = db.scalars(
        select(MembroCirculo.membro_id).where(MembroCirculo.usuario_id == usuario_id).order_by(MembroCirculo.membro_id)
    ).all()
    return [_membro(db, membro_id) for membro_id in ids]


def remover(db: Session, usuario_id: int, membro_id: int) -> None:
    vinculo = or_(
        and_(MembroCirculo.usuario_id == usuario_id, MembroCirculo.membro_id == membro_id),
        and_(MembroCirculo.usuario_id == membro_id, MembroCirculo.membro_id == usuario_id),
    )
    from zonari_api.localizacao import aplicacao as localizacao  # import dentro da função: evita ciclo entre contextos

    if db.execute(delete(MembroCirculo).where(vinculo)).rowcount == 0:
        raise NaoMembro()
    localizacao.esquecer_vinculo(db, usuario_id, membro_id)
    db.commit()


def membro_ids(db: Session, usuario_id: int) -> set[int]:
    """Porta para outros contextos: ids dos membros atuais do círculo."""
    return set(db.scalars(select(MembroCirculo.membro_id).where(MembroCirculo.usuario_id == usuario_id)))


def contar_membros(db: Session, usuario_id: int) -> int:
    return db.scalar(select(func.count()).select_from(MembroCirculo).where(MembroCirculo.usuario_id == usuario_id)) or 0


def _membro(db: Session, usuario_id: int) -> dict:
    from zonari_api.moradia import aplicacao as moradia  # import dentro da função: evita ciclo entre contextos

    usuario = identidade.obter(db, usuario_id)
    nivel = moradia.nivel_da_casa(db, usuario_id)
    # Só nome e nível em texto: lat/lng/h3 da casa nunca saem do círculo.
    return {"usuario_id": usuario_id, "nome": usuario.nome, "nivel_casa": nivel, "tem_casa": nivel is not None}


def eliminar_do_usuario(db: Session, usuario_id: int) -> None:
    """LGPD: apaga convites e vínculos do usuário nos dois sentidos. Não há dono de círculo (vínculo é mútuo): os
    outros membros só perdem o vínculo com ele. Sem commit."""
    db.execute(delete(Convite).where(Convite.usuario_id == usuario_id))
    db.execute(delete(MembroCirculo).where(or_(MembroCirculo.usuario_id == usuario_id, MembroCirculo.membro_id == usuario_id)))
