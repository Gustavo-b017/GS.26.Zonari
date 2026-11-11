import time

import pytest
from fastapi.testclient import TestClient

from zonari_api.compartilhado import limite
from zonari_api.main import app

DADOS = {"nome": "Ana", "email": "ana@exemplo.com", "senha": "senha-forte-1"}


@pytest.fixture(autouse=True)
def limpo():
    limite.limpar()
    yield
    limite.limpar()


def login(client, email, senha="errada-123"):
    return client.post("/api/auth/login", json={"email": email, "senha": senha})


def test_sexta_tentativa_de_login_do_mesmo_email_recebe_429(client):
    client.post("/api/auth/registrar", json=DADOS)
    for _ in range(5):
        assert login(client, DADOS["email"]).status_code == 401
    r = login(client, DADOS["email"])
    assert r.status_code == 429
    assert r.json()["detail"] == "Muitas tentativas. Tente de novo em alguns minutos."
    assert int(r.headers["Retry-After"]) > 0


def test_falhas_de_um_ip_nao_bloqueiam_o_email_para_outro_ip(client):
    client.post("/api/auth/registrar", json=DADOS)
    for _ in range(5):
        assert login(client, DADOS["email"]).status_code == 401  # IP A (testclient)
    assert login(client, DADOS["email"]).status_code == 429  # 6ª tentativa do IP A

    outro_ip = TestClient(app, client=("10.0.0.2", 123))
    assert login(outro_ip, DADOS["email"], DADOS["senha"]).status_code == 200


def test_chaves_vencidas_somem_na_proxima_chamada(monkeypatch):
    agora = [1000.0]
    monkeypatch.setattr(limite.time, "monotonic", lambda: agora[0])
    for i in range(1000):
        limite.checar(f"k{i}", 5, 900)
    assert len(limite._registros) == 1000

    agora[0] += 10_000
    limite.checar("nova", 5, 900)
    assert list(limite._registros) == ["nova"]


def test_email_inexistente_nao_e_muito_mais_rapido_que_existente(client):
    client.post("/api/auth/registrar", json=DADOS)

    def media(email):
        tempos = []
        for _ in range(3):
            inicio = time.perf_counter()
            assert login(client, email).status_code == 401
            tempos.append(time.perf_counter() - inicio)
        return sum(tempos) / len(tempos)

    existente = media(DADOS["email"])
    inexistente = media("ninguem@exemplo.com")
    assert inexistente >= 0.3 * existente


def test_login_com_email_acima_de_254_caracteres_422(client):
    r = login(client, "a" * 250 + "@x.com")
    assert r.status_code == 422
