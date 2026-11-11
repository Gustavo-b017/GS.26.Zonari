"""Engine, Base declarativa e sessão SQLAlchemy 2. SQLite em dev/teste, Postgres em produção (mesma DATABASE_URL)."""
from collections.abc import Iterator
from datetime import UTC, datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from zonari_api.compartilhado.config import DATABASE_URL

# SQLite: uso entre threads do FastAPI. Postgres: sem prepared statements (o pooler de transação do Supabase, porta 6543, não os suporta).
_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {"prepare_threshold": None}
engine = create_engine(DATABASE_URL, connect_args=_args, pool_pre_ping=True)
SessaoLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def agora() -> datetime:
    """UTC sem tzinfo: o SQLite devolve datas sem fuso, então todas as colunas ficam naive em UTC."""
    return datetime.now(UTC).replace(tzinfo=None)


def get_db() -> Iterator[Session]:
    db = SessaoLocal()
    try:
        yield db
    finally:
        db.close()
