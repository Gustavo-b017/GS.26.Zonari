"""Modelo SQLAlchemy da tabela usuarios."""
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from zonari_api.compartilhado.db import Base, agora
from zonari_api.identidade.dominio import PAPEIS, PAPEL_PADRAO


class Usuario(Base):
    __tablename__ = "usuarios"
    __table_args__ = (CheckConstraint(f"papel IN ({', '.join(repr(p) for p in PAPEIS)})", name="ck_usuarios_papel"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    papel: Mapped[str] = mapped_column(String(16), default=PAPEL_PADRAO)
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=agora)
