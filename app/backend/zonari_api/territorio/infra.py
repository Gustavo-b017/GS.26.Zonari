"""Modelo SQLAlchemy da tabela hexagonos (semente da gold + score)."""
from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from zonari_api.compartilhado.db import Base


class Hexagono(Base):
    __tablename__ = "hexagonos"

    h3: Mapped[str] = mapped_column(String(20), primary_key=True)
    score_base: Mapped[float] = mapped_column(Float, default=0.0)
    nivel_atencao: Mapped[str] = mapped_column(String(12), default="baixo")
    bos_90d: Mapped[int] = mapped_column(Integer, default=0)
    bos_furto: Mapped[int] = mapped_column(Integer, default=0)
    bos_roubo: Mapped[int] = mapped_column(Integer, default=0)
    bos_contra_pessoa: Mapped[int] = mapped_column(Integer, default=0)
    bos_outros: Mapped[int] = mapped_column(Integer, default=0)
    total_relatos: Mapped[int] = mapped_column(Integer, default=0)
    bairro: Mapped[str | None] = mapped_column(String(120))
