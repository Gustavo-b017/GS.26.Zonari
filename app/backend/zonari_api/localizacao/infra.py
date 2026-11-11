"""Modelos SQLAlchemy da localização ao vivo: só a última posição (sem histórico) e a allowlist de quem vê."""
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from zonari_api.compartilhado.db import Base


class PosicaoAoVivo(Base):
    __tablename__ = "posicoes_ao_vivo"

    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), primary_key=True)
    lat: Mapped[float] = mapped_column(Float)
    lng: Mapped[float] = mapped_column(Float)
    atualizada_em: Mapped[datetime] = mapped_column(DateTime)


class CompartilhamentoPosicao(Base):
    """`usuario_id` compartilha a posição com `membro_id` (um sentido por linha)."""

    __tablename__ = "compartilhamentos_posicao"
    __table_args__ = (CheckConstraint("usuario_id <> membro_id", name="ck_compartilha_nao_proprio"),)

    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), primary_key=True)
    membro_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), primary_key=True)
