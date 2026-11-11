import sys
import types
from datetime import datetime

import pytest

import zonari_api.moradia
from zonari_api.circulo.infra import Convite, MembroCirculo

SENHA = "senha-forte-1"


@pytest.fixture
def niveis(monkeypatch):
    """Simula moradia.aplicacao.nivel_da_casa (o módulo pode não existir ainda). Devolve {usuario_id: nivel}."""
    tabela: dict[int, str] = {}
    fake = types.SimpleNamespace(nivel_da_casa=lambda db, uid: tabela.get(uid), tem_casa=lambda db, uid: uid in tabela)
    monkeypatch.setitem(sys.modules, "zonari_api.moradia.aplicacao", fake)
    monkeypatch.setattr(zonari_api.moradia, "aplicacao", fake, raising=False)
    return tabela


def cadastrar(client, nome, email):
    r = client.post("/api/auth/registrar", json={"nome": nome, "email": email, "senha": SENHA}).json()
    return r["token"], r["usuario"]["id"]


def cab(token):
    return {"Authorization": f"Bearer {token}"}


def convite(client, token):
    return client.post("/api/circulo/convite", headers=cab(token)).json()["codigo"]


def test_convite_exige_token(client):
    assert client.post("/api/circulo/convite").status_code == 401


def test_convite_devolve_codigo_e_expiracao(client):
    token, _ = cadastrar(client, "Ana", "ana@x.com")
    r = client.post("/api/circulo/convite", headers=cab(token))
    assert r.status_code == 200
    corpo = r.json()
    assert len(corpo["codigo"]) == 6
    assert corpo["expira_em"]


def test_entrar_cria_vinculo_mutuo_com_nivel_da_casa(client, niveis):
    token_a, id_a = cadastrar(client, "Ana", "ana@x.com")
    token_b, id_b = cadastrar(client, "Bia", "bia@x.com")
    niveis[id_a] = "elevado"

    r = client.post("/api/circulo/entrar", json={"codigo": convite(client, token_a)}, headers=cab(token_b))
    assert r.status_code == 200
    assert r.json() == {"usuario_id": id_a, "nome": "Ana", "nivel_casa": "elevado", "tem_casa": True}

    lista_a = client.get("/api/circulo", headers=cab(token_a)).json()
    assert lista_a == [{"usuario_id": id_b, "nome": "Bia", "nivel_casa": None, "tem_casa": False}]
    lista_b = client.get("/api/circulo", headers=cab(token_b)).json()
    assert [m["usuario_id"] for m in lista_b] == [id_a]


def test_codigo_aceita_minusculas_e_espacos(client, niveis):
    token_a, _ = cadastrar(client, "Ana", "ana@x.com")
    token_b, _ = cadastrar(client, "Bia", "bia@x.com")
    codigo = convite(client, token_a)
    r = client.post("/api/circulo/entrar", json={"codigo": f"  {codigo.lower()} "}, headers=cab(token_b))
    assert r.status_code == 200


def test_codigo_e_de_uso_unico(client, niveis):
    token_a, _ = cadastrar(client, "Ana", "ana@x.com")
    token_b, _ = cadastrar(client, "Bia", "bia@x.com")
    token_c, _ = cadastrar(client, "Caio", "caio@x.com")
    codigo = convite(client, token_a)
    assert client.post("/api/circulo/entrar", json={"codigo": codigo}, headers=cab(token_b)).status_code == 200
    r = client.post("/api/circulo/entrar", json={"codigo": codigo}, headers=cab(token_c))
    assert r.status_code == 404
    assert r.json()["detail"] == "Código inválido ou expirado."


def test_codigo_inexistente_404(client, niveis):
    token_b, _ = cadastrar(client, "Bia", "bia@x.com")
    r = client.post("/api/circulo/entrar", json={"codigo": "XXXXXX"}, headers=cab(token_b))
    assert r.status_code == 404


def test_codigo_expirado_404(client, banco, niveis):
    token_a, _ = cadastrar(client, "Ana", "ana@x.com")
    token_b, _ = cadastrar(client, "Bia", "bia@x.com")
    codigo = convite(client, token_a)
    with banco() as db:
        db.query(Convite).update({Convite.expira_em: datetime(2000, 1, 1)})
        db.commit()
    r = client.post("/api/circulo/entrar", json={"codigo": codigo}, headers=cab(token_b))
    assert r.status_code == 404


def test_nao_entra_no_proprio_circulo_409(client, niveis):
    token_a, _ = cadastrar(client, "Ana", "ana@x.com")
    r = client.post("/api/circulo/entrar", json={"codigo": convite(client, token_a)}, headers=cab(token_a))
    assert r.status_code == 409
    assert r.json()["detail"] == "Você não pode entrar no próprio círculo."


def test_nao_duplica_membro_409(client, niveis):
    token_a, _ = cadastrar(client, "Ana", "ana@x.com")
    token_b, _ = cadastrar(client, "Bia", "bia@x.com")
    assert client.post("/api/circulo/entrar", json={"codigo": convite(client, token_a)}, headers=cab(token_b)).status_code == 200
    r = client.post("/api/circulo/entrar", json={"codigo": convite(client, token_a)}, headers=cab(token_b))
    assert r.status_code == 409
    assert r.json()["detail"] == "Essa pessoa já está no seu círculo."


def test_remover_apaga_nos_dois_sentidos(client, niveis):
    token_a, id_a = cadastrar(client, "Ana", "ana@x.com")
    token_b, id_b = cadastrar(client, "Bia", "bia@x.com")
    client.post("/api/circulo/entrar", json={"codigo": convite(client, token_a)}, headers=cab(token_b))

    r = client.delete(f"/api/circulo/{id_b}", headers=cab(token_a))
    assert r.status_code == 204
    assert r.content == b""
    assert client.get("/api/circulo", headers=cab(token_a)).json() == []
    assert client.get("/api/circulo", headers=cab(token_b)).json() == []


def test_remover_quem_nao_e_membro_404(client, niveis):
    token_a, _ = cadastrar(client, "Ana", "ana@x.com")
    _, id_c = cadastrar(client, "Caio", "caio@x.com")
    r = client.delete(f"/api/circulo/{id_c}", headers=cab(token_a))
    assert r.status_code == 404


def test_membro_nao_expoe_localizacao(client, niveis):
    token_a, _ = cadastrar(client, "Ana", "ana@x.com")
    token_b, id_b = cadastrar(client, "Bia", "bia@x.com")
    client.post("/api/circulo/entrar", json={"codigo": convite(client, token_a)}, headers=cab(token_b))
    membro = client.get("/api/circulo", headers=cab(token_a)).json()[0]
    assert set(membro) == {"usuario_id", "nome", "nivel_casa", "tem_casa"}


def test_entrar_com_vinculo_ja_gravado_no_sentido_inverso_409(client, banco, niveis):
    """Colisão de PK no commit da membresia vira JaMembro (409); o código não é consumido (rollback)."""
    token_a, id_a = cadastrar(client, "Ana", "ana@x.com")
    token_b, id_b = cadastrar(client, "Bia", "bia@x.com")
    codigo = convite(client, token_a)
    with banco() as db:
        db.add(MembroCirculo(usuario_id=id_a, membro_id=id_b))  # só a direção (Ana, Bia); a checagem olha (Bia, Ana)
        db.commit()
    r = client.post("/api/circulo/entrar", json={"codigo": codigo}, headers=cab(token_b))
    assert r.status_code == 409
    assert r.json()["detail"] == "Essa pessoa já está no seu círculo."
    with banco() as db:
        assert db.get(Convite, codigo) is not None


def test_gerar_convite_troca_codigo_em_colisao(client, monkeypatch, niveis):
    from zonari_api.circulo import dominio

    token_a, _ = cadastrar(client, "Ana", "ana@x.com")
    existente = convite(client, token_a)
    codigos = iter([existente, "NOVO01"])
    monkeypatch.setattr(dominio, "gerar_codigo", lambda: next(codigos))
    r = client.post("/api/circulo/convite", headers=cab(token_a))
    assert r.status_code == 200
    assert r.json()["codigo"] == "NOVO01"


def test_convite_expira_em_com_fuso(client):
    token, _ = cadastrar(client, "Ana", "ana@x.com")
    assert client.post("/api/circulo/convite", headers=cab(token)).json()["expira_em"].endswith("+00:00")
