"""Modelos SQLAlchemy de pontos e confirmações. FK para usuarios só por nome de tabela (sem importar identidade.infra)."""
from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, Float, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from zonari_api.atencao.dominio import TIPOS_PONTO
from zonari_api.compartilhado.db import Base, agora


class Ponto(Base):
    __tablename__ = "pontos"
    __table_args__ = (CheckConstraint(f"tipo IN ({', '.join(repr(t) for t in TIPOS_PONTO)})", name="ck_pontos_tipo"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    autor_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"))  # NULL = autor excluiu a conta (LGPD)
    tipo: Mapped[str] = mapped_column(String(24))
    descricao: Mapped[str | None] = mapped_column(String(140))
    lat: Mapped[float] = mapped_column(Float)
    lng: Mapped[float] = mapped_column(Float)
    h3: Mapped[str] = mapped_column(String(20), index=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=agora)
    expira_em: Mapped[datetime] = mapped_column(DateTime)
    oculto: Mapped[bool] = mapped_column(Boolean, default=False)


class Confirmacao(Base):
    """Uma confirmação por morador e ponto (unique). `usuario_id` NULL = morador excluiu a conta: a linha fica anonimizada
    para o score não mudar (NULLs não colidem no unique)."""

    __tablename__ = "confirmacoes"
    __table_args__ = (UniqueConstraint("ponto_id", "usuario_id", name="uq_confirmacao_ponto_usuario"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    ponto_id: Mapped[int] = mapped_column(ForeignKey("pontos.id", ondelete="CASCADE"))
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"))
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=agora)
