"""Casos de uso da IA: aviso do hexágono (sob demanda, persistido no banco por 24 h por hexágono) e bot de dúvidas.
Dados vêm de territorio.aplicacao.detalhe (BOs e pontos reais). Libera a conexão do banco antes de esperar o LLM."""
from sqlalchemy.orm import Session

from zonari_api.compartilhado.db import agora
from zonari_api.ia import dominio, infra
from zonari_api.territorio import aplicacao as territorio_app
from zonari_api.territorio.aplicacao import HexagonoNaoEncontrado  # noqa: F401  (reexportado para a api)


class IAIndisponivel(Exception):
    """Sem chave configurada ou chave recusada pelo provedor."""


def _configuracao():
    cfg = infra.configuracao()
    if cfg is None:
        raise IAIndisponivel()
    return cfg


def aviso_do_hexagono(db: Session, h3: str) -> dict:
    """{estado, aviso, gerado_em}. estado: publicado | indisponivel (não publicável ou modelo fora do ar) | sem_dados."""
    det = territorio_app.detalhe(db, h3, None)
    pontos = det["pontos"]
    assinatura, agora_ = dominio.assinatura(pontos), agora()
    guardado, bind = infra.aviso_obter(db, h3), db.get_bind()
    db.close()  # a conexão não fica presa durante a chamada ao modelo
    if guardado and dominio.cache_vale(guardado[0], guardado[1], assinatura, agora_):
        return {"estado": "publicado", "aviso": guardado[2], "gerado_em": guardado[0]}
    relatos = dominio.relatos_para_ia(pontos)
    if dominio.sem_dados(relatos, det["bos_12m"]):
        return {"estado": "sem_dados", "aviso": None, "gerado_em": None}
    cfg = _configuracao()
    bos = dominio.bos_para_ia(det["bos_12m"], det["bos_por_categoria"])
    try:
        r = infra.gerar_aviso(h3, det["bairro"] or "Área sem bairro identificado", bos, relatos, cfg)
    except infra.ChaveRecusada:
        raise IAIndisponivel()
    publicavel = r["publicavel"]
    resposta = {"estado": "publicado" if publicavel else "indisponivel", "aviso": r["aviso"] if publicavel else None, "gerado_em": agora_}
    if r["origem"] == "modelo" and publicavel:  # fallback/não publicável não persiste: a próxima abertura tenta de novo
        with Session(bind, expire_on_commit=False) as sessao:  # sessão curta só para gravar
            infra.aviso_gravar(sessao, h3, agora_, assinatura, r["aviso"], r["modelo"])
    return resposta


def perguntar(db: Session, pergunta: str) -> dict:
    texto = dominio.validar_pergunta(pergunta)
    db.close()
    cfg = _configuracao()
    try:
        return infra.responder(texto, cfg)
    except infra.ChaveRecusada:
        raise IAIndisponivel()
