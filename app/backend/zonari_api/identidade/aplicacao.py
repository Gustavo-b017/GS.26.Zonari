"""Casos de uso de identidade. Recebem a Session e devolvem entidades ou lançam exceções de domínio."""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from zonari_api.compartilhado.seguranca import hash_senha, verificar_senha
from zonari_api.identidade.dominio import PAPEL_PADRAO
from zonari_api.identidade.infra import Usuario


class EmailJaUsado(Exception):
    pass


class CredenciaisInvalidas(Exception):
    pass


def registrar(db: Session, nome: str, email: str, senha: str) -> Usuario:
    """Recebe nome, e-mail normalizado e senha já validados (ver dominio)."""
    if db.scalar(select(Usuario.id).where(Usuario.email == email)) is not None:
        raise EmailJaUsado()
    usuario = Usuario(nome=nome, email=email, senha_hash=hash_senha(senha), papel=PAPEL_PADRAO)
    db.add(usuario)
    try:
        db.commit()
    except IntegrityError:  # corrida entre dois cadastros do mesmo e-mail
        db.rollback()
        raise EmailJaUsado()
    return usuario


# Hash fictício: e-mail inexistente também paga o custo do bcrypt, para não revelar cadastro pelo tempo.
_HASH_FICTICIO = hash_senha("senha-ficticia-para-tempo-constante")


def autenticar(db: Session, email: str, senha: str) -> Usuario:
    usuario = db.scalar(select(Usuario).where(Usuario.email == email))
    if usuario is None:
        verificar_senha(senha, _HASH_FICTICIO)
        raise CredenciaisInvalidas()
    if not verificar_senha(senha, usuario.senha_hash):
        raise CredenciaisInvalidas()
    return usuario


def obter(db: Session, usuario_id: int) -> Usuario | None:
    return db.get(Usuario, usuario_id)


def tem_casa(db: Session, usuario_id: int) -> bool:
    from zonari_api.moradia.aplicacao import tem_casa as _tem_casa  # import aqui: evita ciclo identidade <-> moradia

    return _tem_casa(db, usuario_id)


def resumo(db: Session, usuario_id: int) -> dict:
    # imports dentro da função: atencao e circulo leem identidade, evita ciclo
    from zonari_api.atencao import aplicacao as atencao
    from zonari_api.circulo import aplicacao as circulo

    relatos, confirmacoes = atencao.contar_do_usuario(db, usuario_id)
    return {"relatos": relatos, "confirmacoes": confirmacoes, "membros_circulo": circulo.contar_membros(db, usuario_id)}


def excluir_conta(db: Session, usuario_id: int, senha: str) -> None:
    """LGPD, regra [DECIDIDO 2026-11-13]: apaga usuário, casa, círculo e localização; pontos e confirmações ficam
    anonimizados (NULL). Exige a senha (CredenciaisInvalidas). Uma transação só: falhou, nada muda."""
    usuario = db.get(Usuario, usuario_id)
    if usuario is None or not verificar_senha(senha, usuario.senha_hash):
        raise CredenciaisInvalidas()
    # imports dentro da função: os contextos leem identidade, evita ciclo
    from zonari_api.atencao import aplicacao as atencao
    from zonari_api.circulo import aplicacao as circulo
    from zonari_api.localizacao import aplicacao as localizacao
    from zonari_api.moradia import aplicacao as moradia

    atencao.anonimizar_do_usuario(db, usuario_id)
    circulo.eliminar_do_usuario(db, usuario_id)
    localizacao.eliminar_do_usuario(db, usuario_id)
    moradia.excluir_casa(db, usuario_id, commit=False)
    db.delete(usuario)
    db.commit()
