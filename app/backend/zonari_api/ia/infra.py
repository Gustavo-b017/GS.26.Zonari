"""Adaptador do pacote zonari_ia (Entregaveis/IA.Generativa) e tabela de avisos persistidos.

Importações do zonari_ia são lazy: o app sobe mesmo sem o pacote ou sem chave. O caminho vem de `ZONARI_IA_PATH`
(padrão `<repo>/Entregaveis/IA.Generativa`; no container, /app/ia) e entra no sys.path com `append`.
Chave só por env (`OPENROUTER_API_KEY`); nada aqui a loga."""
import dataclasses
import os
import sys
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from sqlalchemy import JSON, DateTime, String
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, Session, mapped_column

from zonari_api.compartilhado.db import Base

_PADRAO = Path(__file__).resolve().parents[4] / "Entregaveis" / "IA.Generativa"
# ponytail: a requisição web espera o LLM; 20 s por tentativa, 2 esperas (1 s, 2 s) e até 3 modelos => pior caso ~3 min,
# abaixo do limite de 230 s do Azure. Se os modelos free ficarem lentos, mover para tarefa em segundo plano.
_TIMEOUT_S = 20
_BACKOFF = (1, 2)


class ChaveRecusada(Exception):
    """O provedor recusou a chave (401/403)."""


def _preparar() -> None:
    caminho = os.environ.get("ZONARI_IA_PATH") or str(_PADRAO)
    if caminho not in sys.path:
        sys.path.append(caminho)


def configuracao():
    """Config do zonari_ia, ou None quando não há OPENROUTER_API_KEY."""
    _preparar()
    from zonari_ia import config

    cfg = config.carregar()
    return dataclasses.replace(cfg, timeout=_TIMEOUT_S, backoff=_BACKOFF) if cfg.chave else None


def gerar_aviso(h3: str, nome: str, bos: dict, relatos: list[dict], cfg) -> dict:
    """Roda o pipeline do aviso. Devolve {publicavel, origem, aviso, modelo}; `aviso` só com os campos de exibição."""
    _preparar()
    from zonari_ia.aviso import gerar_aviso as gerar
    from zonari_ia.llm import LLMAuthErro
    from zonari_ia.schemas import Hexagono

    hexagono = Hexagono.model_validate({"h3_index": h3, "nome_referencia": nome, "bos": bos, "relatos": relatos})
    try:
        r = gerar(hexagono, cfg)
    except LLMAuthErro as erro:
        raise ChaveRecusada() from erro
    a = r.aviso
    exibir = {"resumo": a.resumo, "nivel": a.nivel, "categorias": list(a.categorias), "recomendacoes": list(a.recomendacoes)}
    return {"publicavel": r.publicavel, "origem": r.origem, "aviso": exibir, "modelo": r.meta.modelo or None}


@lru_cache(maxsize=1)
def _base():
    from zonari_ia.recuperacao import carregar_base

    return carregar_base()


def responder(pergunta: str, cfg) -> dict:
    """Uma pergunta ao bot (sem histórico entre chamadas). Devolve {resposta, fontes, confianca, fora_do_escopo}."""
    _preparar()
    from zonari_ia.bot import Bot
    from zonari_ia.llm import LLMAuthErro

    try:
        resposta, _ = Bot(cfg, _base()).perguntar(pergunta)
    except LLMAuthErro as erro:
        raise ChaveRecusada() from erro
    return resposta.model_dump()


class AvisoHexagono(Base):
    """Aviso gerado pelo modelo, uma linha por hexágono (upsert). `assinatura` = ids dos pontos ativos na geração."""
    __tablename__ = "aviso_hexagono"

    h3: Mapped[str] = mapped_column(String(20), primary_key=True)
    assinatura: Mapped[list] = mapped_column(JSON)
    aviso: Mapped[dict] = mapped_column(JSON)
    modelo: Mapped[str | None] = mapped_column(String(120))
    gerado_em: Mapped[datetime] = mapped_column(DateTime)


def aviso_obter(db: Session, h3: str) -> tuple[datetime, tuple[int, ...], dict] | None:
    linha = db.get(AvisoHexagono, h3)
    return (linha.gerado_em, tuple(linha.assinatura), linha.aviso) if linha else None


def aviso_gravar(db: Session, h3: str, gerado_em: datetime, assinatura: tuple[int, ...], aviso: dict, modelo: str | None) -> None:
    """Upsert por h3. Corrida (dois pedidos geraram juntos): o perdedor do INSERT refaz como UPDATE; vale o último."""
    for _ in range(2):
        db.merge(AvisoHexagono(h3=h3, assinatura=list(assinatura), aviso=aviso, modelo=modelo, gerado_em=gerado_em))
        try:
            db.commit()
            return
        except IntegrityError:
            db.rollback()
