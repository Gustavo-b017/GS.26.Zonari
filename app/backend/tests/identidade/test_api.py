import pytest
from fastapi import HTTPException

from zonari_api.compartilhado.seguranca import exigir_operador, ler_token
from zonari_api.identidade.infra import Usuario

DADOS = {"nome": "Ana", "email": "Ana@Exemplo.com", "senha": "senha-forte-1"}


def registrar(client, **extra):
    return client.post("/api/auth/registrar", json={**DADOS, **extra})


def cabecalho(token):
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_registrar_normaliza_email_e_devolve_token(client):
    r = registrar(client)
    assert r.status_code == 201
    corpo = r.json()
    assert corpo["token"]
    assert corpo["usuario"]["email"] == "ana@exemplo.com"
    assert corpo["usuario"]["papel"] == "morador"
    assert corpo["usuario"]["tem_casa"] is False
    assert "senha_hash" not in corpo["usuario"]


def test_registrar_email_repetido_409(client):
    registrar(client)
    r = registrar(client, email="ANA@exemplo.com")
    assert r.status_code == 409
    assert r.json()["detail"] == "E-mail já cadastrado."


def test_senha_curta_422(client):
    r = registrar(client, senha="curta")
    assert r.status_code == 422
    assert r.json()["detail"] == "A senha precisa ter pelo menos 8 caracteres."


def test_login_ok_e_invalido(client):
    registrar(client)
    ok = client.post("/api/auth/login", json={"email": "ANA@exemplo.com", "senha": DADOS["senha"]})
    assert ok.status_code == 200
    assert ok.json()["token"]
    ruim = client.post("/api/auth/login", json={"email": DADOS["email"], "senha": "errada-123"})
    assert ruim.status_code == 401
    assert ruim.json()["detail"] == "E-mail ou senha inválidos."


def test_me_com_token(client):
    token = registrar(client).json()["token"]
    r = client.get("/api/me", headers=cabecalho(token))
    assert r.status_code == 200
    assert r.json()["email"] == "ana@exemplo.com"


def test_me_sem_token_401(client):
    assert client.get("/api/me").status_code == 401


def test_me_token_invalido_401(client):
    assert client.get("/api/me", headers=cabecalho("lixo")).status_code == 401


def test_exigir_operador_com_token_de_morador_e_de_operador(client, banco):
    token_morador = registrar(client).json()["token"]
    with banco() as db:
        db.query(Usuario).filter(Usuario.email == "ana@exemplo.com").update({"papel": "operador"})
        db.commit()
    token_operador = client.post("/api/auth/login", json={"email": DADOS["email"], "senha": DADOS["senha"]}).json()["token"]

    assert exigir_operador(ler_token(token_operador)).papel == "operador"
    with pytest.raises(HTTPException) as erro:
        exigir_operador(ler_token(token_morador))
    assert erro.value.status_code == 403
