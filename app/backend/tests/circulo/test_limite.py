import pytest

from zonari_api.compartilhado import limite


@pytest.fixture(autouse=True)
def limpo():
    limite.limpar()
    yield
    limite.limpar()


def test_decima_primeira_tentativa_de_entrar_recebe_429(client):
    token = client.post(
        "/api/auth/registrar", json={"nome": "Ana", "email": "ana@exemplo.com", "senha": "senha-forte-1"}
    ).json()["token"]
    cab = {"Authorization": f"Bearer {token}"}
    for _ in range(10):
        assert client.post("/api/circulo/entrar", json={"codigo": "ABC123"}, headers=cab).status_code == 404
    r = client.post("/api/circulo/entrar", json={"codigo": "ABC123"}, headers=cab)
    assert r.status_code == 429
    assert r.json()["detail"] == "Muitas tentativas. Tente de novo em alguns minutos."
