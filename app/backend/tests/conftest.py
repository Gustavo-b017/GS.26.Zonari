import os

os.environ["ZONARI_AMBIENTE"] = "teste"
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET"] = "segredo-de-teste-nao-usar-em-producao-0123456789"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from zonari_api.compartilhado.db import Base, get_db  # noqa: E402
from zonari_api.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def limpar_limite():
    from zonari_api.compartilhado import limite

    limite.limpar()
    yield
    limite.limpar()


@pytest.fixture
def banco():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    sessao = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def sobrescrita():
        db = sessao()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = sobrescrita
    yield sessao
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def client(banco):
    with TestClient(app) as c:
        yield c
