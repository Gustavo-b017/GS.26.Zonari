"""Modelos SQLAlchemy de pontos e confirmações. FK para usuarios só por nome de tabela (sem importar identidade.infra)."""
from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from zonari_api.atencao.dominio import TIPOS_PONTO
from zonari_api.compartilhado.db import Base, agora


class Ponto(Base):
    __tablename__ = "pontos"
    __table_args__ = (CheckConstraint(f"tipo IN ({', '.join(repr(t) for t in TIPOS_PONTO)})", name="ck_pontos_tipo"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    autor_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    tipo: Mapped[str] = mapped_column(String(24))
    descricao: Mapped[str | None] = mapped_column(String(140))
    lat: Mapped[float] = mapped_column(Float)
    lng: Mapped[float] = mapped_column(Float)
    h3: Mapped[str] = mapped_column(String(20), index=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=agora)
    expira_em: Mapped[datetime] = mapped_column(DateTime)
    oculto: Mapped[bool] = mapped_column(Boolean, default=False)


class Confirmacao(Base):
    """PK composta (ponto_id, usuario_id): uma confirmação por morador e ponto."""

    __tablename__ = "confirmacoes"

    ponto_id: Mapped[int] = mapped_column(ForeignKey("pontos.id", ondelete="CASCADE"), primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), primary_key=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=agora)
