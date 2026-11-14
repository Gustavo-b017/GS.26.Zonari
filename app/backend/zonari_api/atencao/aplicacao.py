"""Casos de uso de atenção. Recebem a Session; `confirmados_ativos_por_h3`, `confirmados_com_morador_por_h3` e `pontos_do_hex` são as portas usadas por territorio."""
from h3 import grid_disk
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from zonari_api.atencao import dominio
from zonari_api.atencao.infra import Confirmacao, Ponto
from zonari_api.compartilhado.db import agora
from zonari_api.compartilhado.geo import celula
from zonari_api.compartilhado.tempo import iso_utc

MSG_JA_RELATOU = "Você já relatou isto aqui."
MSG_JA_CONFIRMOU = "Você já confirmou este ponto."


class PontoNaoEncontrado(Exception):
    pass


class ConfirmacaoRecusada(Exception):
    pass


def _visiveis() -> tuple:
    return (Ponto.oculto.is_(False), Ponto.expira_em > agora())


def _dict(ponto: Ponto, confirmacoes: int, usuario_id: int | None, ja_confirmei: bool) -> dict:
    return {
        "id": ponto.id,
        "tipo": ponto.tipo,
        "descricao": ponto.descricao,
        "lat": ponto.lat,
        "lng": ponto.lng,
        "h3": ponto.h3,
        "confirmacoes": confirmacoes,
        "confirmado": dominio.confirmado(confirmacoes),
        "gravidade": dominio.gravidade(confirmacoes),
        "criado_em": iso_utc(ponto.criado_em),  # ponto único de datas dos pontos; hexágono devolve este dict sem DTO
        "expira_em": iso_utc(ponto.expira_em),
        "meu": usuario_id is not None and ponto.autor_id == usuario_id,
        "ja_confirmei": ja_confirmei,
    }


def _formatar(db: Session, ponto: Ponto, usuario_id: int | None) -> dict:
    n = db.scalar(select(func.count()).select_from(Confirmacao).where(Confirmacao.ponto_id == ponto.id)) or 0
    ja = usuario_id is not None and _confirmou(db, ponto.id, usuario_id)
    return _dict(ponto, n, usuario_id, ja)


def _listar(db: Session, condicoes: list, usuario_id: int | None) -> list[dict]:
    contagem = select(Confirmacao.ponto_id, func.count().label("n")).group_by(Confirmacao.ponto_id).subquery()
    linhas = db.execute(
        select(Ponto, func.coalesce(contagem.c.n, 0))
        .outerjoin(contagem, contagem.c.ponto_id == Ponto.id)
        .where(*_visiveis(), *condicoes)
        .order_by(Ponto.id)
    ).all()
    meus = set()
    if usuario_id is not None:
        meus = set(db.scalars(select(Confirmacao.ponto_id).where(Confirmacao.usuario_id == usuario_id)))
    return [_dict(ponto, n, usuario_id, ponto.id in meus) for ponto, n in linhas]


def _visivel(db: Session, ponto_id: int) -> Ponto:
    ponto = db.scalar(select(Ponto).where(Ponto.id == ponto_id, *_visiveis()))
    if ponto is None:
        raise PontoNaoEncontrado()
    return ponto


def _confirmou(db: Session, ponto_id: int, usuario_id: int) -> bool:
    return db.scalar(
        select(Confirmacao.id).where(Confirmacao.ponto_id == ponto_id, Confirmacao.usuario_id == usuario_id)
    ) is not None


def _gravar_confirmacao(db: Session, ponto: Ponto, usuario_id: int) -> None:
    db.add(Confirmacao(ponto_id=ponto.id, usuario_id=usuario_id, criado_em=agora()))
    try:
        db.commit()
    except IntegrityError:  # corrida entre duas confirmações do mesmo morador
        db.rollback()
        raise ConfirmacaoRecusada(MSG_JA_CONFIRMOU)


def _proximo(db: Session, tipo: str, lat: float, lng: float, h3: str) -> Ponto | None:
    """Ponto ativo do mesmo tipo a até 50 m. Busca só no hexágono e nos vizinhos (k=1)."""
    candidatos = db.scalars(
        select(Ponto).where(Ponto.tipo == tipo, Ponto.h3.in_(list(grid_disk(h3, 1))), *_visiveis())
    ).all()
    proximos = [p for p in candidatos if dominio.esta_perto(lat, lng, p.lat, p.lng)]
    return min(proximos, key=lambda p: dominio.distancia_m(lat, lng, p.lat, p.lng), default=None)


def criar(db: Session, usuario_id: int, tipo: str, descricao: str | None, lat: float, lng: float) -> dict:
    tipo = dominio.validar_tipo(tipo)
    descricao = dominio.validar_descricao(descricao)
    dominio.validar_local(lat, lng)
    h3 = celula(lat, lng)
    existente = _proximo(db, tipo, lat, lng, h3)
    if existente is not None:
        ja = _confirmou(db, existente.id, usuario_id)
        if dominio.ja_relatou(existente.autor_id, usuario_id, ja):
            raise ConfirmacaoRecusada(MSG_JA_RELATOU)
        _gravar_confirmacao(db, existente, usuario_id)
        return {**_formatar(db, existente, usuario_id), "agrupado": True}
    criado = agora()
    ponto = Ponto(
        autor_id=usuario_id,
        tipo=tipo,
        descricao=descricao,
        lat=lat,
        lng=lng,
        h3=h3,
        criado_em=criado,
        expira_em=dominio.expira_em(criado),
    )
    db.add(ponto)
    db.commit()
    return {**_formatar(db, ponto, usuario_id), "agrupado": False}


def confirmar(db: Session, ponto_id: int, usuario_id: int) -> dict:
    ponto = _visivel(db, ponto_id)
    ja = _confirmou(db, ponto_id, usuario_id)
    motivo = dominio.motivo_nao_confirmar(ponto.autor_id, usuario_id, ja)
    if motivo:
        raise ConfirmacaoRecusada(motivo)
    _gravar_confirmacao(db, ponto, usuario_id)
    return _formatar(db, ponto, usuario_id)


def ocultar(db: Session, ponto_id: int, usuario_id: int) -> dict:
    ponto = _visivel(db, ponto_id)
    ponto.oculto = True
    db.commit()
    return _formatar(db, ponto, usuario_id)


def listar_bbox(db: Session, bbox: tuple[float, float, float, float], usuario_id: int | None = None) -> list[dict]:
    min_lng, min_lat, max_lng, max_lat = bbox
    return _listar(db, [Ponto.lng.between(min_lng, max_lng), Ponto.lat.between(min_lat, max_lat)], usuario_id)


# Portas para outros contextos
def confirmados_ativos_por_h3(db: Session, h3s: list[str] | None = None) -> dict[str, int]:
    filtro = [] if h3s is None else [Ponto.h3.in_(h3s)]
    linhas = db.execute(
        select(Ponto.h3, func.count())
        .where(*_visiveis(), *filtro, Ponto.id.in_(select(Confirmacao.ponto_id)))
        .group_by(Ponto.h3)
    ).all()
    return {h3: n for h3, n in linhas}


def confirmados_com_morador_por_h3(db: Session, h3s: list[str] | None = None) -> dict[str, tuple[int, int]]:
    """h3 -> (pontos confirmados e ativos, quantos têm morador verificado como autor ou confirmador).
    3 queries, sem N+1: pontos, confirmações e casas ocr_* dos usuários envolvidos. Autor/confirmador NULL = sem casa."""
    from zonari_api.moradia.dominio import ORIGENS_OCR
    from zonari_api.moradia.infra import Casa
    from zonari_api.territorio import dominio as territorio

    filtro = [] if h3s is None else [Ponto.h3.in_(h3s)]
    pontos = db.execute(
        select(Ponto.id, Ponto.h3, Ponto.autor_id)
        .where(*_visiveis(), *filtro, Ponto.id.in_(select(Confirmacao.ponto_id)))
    ).all()
    envolvidos: dict[int, set[int]] = {pid: {a} if a is not None else set() for pid, _, a in pontos}
    for pid, uid in db.execute(
        select(Confirmacao.ponto_id, Confirmacao.usuario_id)
        .join(Ponto, Ponto.id == Confirmacao.ponto_id)
        .where(*_visiveis(), *filtro, Confirmacao.usuario_id.is_not(None))
    ):
        envolvidos[pid].add(uid)
    usuarios = set().union(*envolvidos.values())
    # ponytail: IN com todos os usuários envolvidos; paginar se passar de ~30 mil usuários distintos.
    casas = {
        uid: (origem, h3)
        for uid, origem, h3 in db.execute(
            select(Casa.usuario_id, Casa.origem, Casa.h3).where(Casa.usuario_id.in_(usuarios), Casa.origem.in_(ORIGENS_OCR))
        )
    }
    saida: dict[str, tuple[int, int]] = {}
    for pid, h3, _ in pontos:
        n, m = saida.get(h3, (0, 0))
        verificado = any(
            territorio.morador_verificado(*casas[u], h3) for u in envolvidos[pid] if u in casas
        )
        saida[h3] = (n + 1, m + verificado)
    return saida


def pontos_do_hex(db: Session, h3: str, usuario_id: int | None) -> list[dict]:
    return _listar(db, [Ponto.h3 == h3], usuario_id)


def contar_do_usuario(db: Session, usuario_id: int) -> tuple[int, int]:
    """(relatos, confirmacoes) do usuário, só de pontos não ocultos (inclui expirados)."""
    relatos = db.scalar(
        select(func.count()).select_from(Ponto).where(Ponto.autor_id == usuario_id, Ponto.oculto.is_(False))
    ) or 0
    confirmacoes = db.scalar(
        select(func.count()).select_from(Confirmacao).join(Ponto, Ponto.id == Confirmacao.ponto_id)
        .where(Confirmacao.usuario_id == usuario_id, Ponto.oculto.is_(False))
    ) or 0
    return relatos, confirmacoes


def anonimizar_do_usuario(db: Session, usuario_id: int) -> None:
    """LGPD: pontos e confirmações do usuário ficam com autor/usuário NULL (score e gravidade não mudam). Sem commit."""
    db.execute(update(Ponto).where(Ponto.autor_id == usuario_id).values(autor_id=None))
    db.execute(update(Confirmacao).where(Confirmacao.usuario_id == usuario_id).values(usuario_id=None))
