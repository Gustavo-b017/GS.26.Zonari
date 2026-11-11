"""Datas de saída da API: o banco guarda UTC sem fuso; o JSON sai em ISO 8601 com fuso (+00:00)."""
from datetime import UTC, datetime
from typing import Annotated

from pydantic import PlainSerializer


def iso_utc(valor: datetime) -> str:
    """Naive é tratado como UTC (convenção de `db.agora()`); aware é convertido para UTC."""
    if valor.tzinfo is None:
        valor = valor.replace(tzinfo=UTC)
    return valor.astimezone(UTC).isoformat()


DataUTC = Annotated[datetime, PlainSerializer(iso_utc, return_type=str)]
