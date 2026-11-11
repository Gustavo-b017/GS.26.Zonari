"""Modelos SQLAlchemy de convites e membros do círculo."""
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from zonari_api.compartilhado.db import Base


class Convite(Base):
    __tablename__ = "convites"

    codigo: Mapped[str] = mapped_column(String(6), primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"))
    expira_em: Mapped[datetime] = mapped_column(DateTime)


class MembroCirculo(Base):
    """Uma linha por sentido; o vínculo é mútuo, então o caso de uso grava as duas direções."""

    __tablename__ = "membros_circulo"
    __table_args__ = (CheckConstraint("usuario_id <> membro_id", name="ck_membro_nao_proprio"),)

    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), primary_key=True)
    membro_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), primary_key=True)
