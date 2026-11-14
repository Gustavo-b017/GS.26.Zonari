"""Exclusão de conta e de casa (LGPD): regra [DECIDIDO 2026-11-13] = anonimizar pontos e confirmações."""
from sqlalchemy import func, select

from zonari_api.atencao.infra import Confirmacao, Ponto
from zonari_api.circulo.infra import MembroCirculo
from zonari_api.compartilhado.geo import celula
from zonari_api.identidade.infra import Usuario
from zonari_api.moradia.infra import Casa

SP = {"lat": -23.5505, "lng": -46.6333}
BBOX = "-46.83,-24.01,-46.36,-23.35"


def cadastrar(client, email):
    r = client.post("/api/auth/registrar", json={"nome": "Ana", "email": email, "senha": "senha-forte-1"})
    return {"Authorization": f"Bearer {r.json()['token']}"}, r.json()["usuario"]["id"]


def montar(client):
    """a (alvo) tem casa, ponto próprio, confirmação em ponto de b e círculo com b; b e c são outros moradores."""
    a, a_id = cadastrar(client, "a@exemplo.com")
    b, b_id = cadastrar(client, "b@exemplo.com")
    c, _ = cadastrar(client, "c@exemplo.com")
    assert client.post("/api/casa/manual", headers=a, json=SP).status_code == 200
    ponto_a = client.post("/api/pontos", headers=a, json={"tipo": "luz_apagada", **SP}).json()["id"]
    client.post(f"/api/pontos/{ponto_a}/confirmar", headers=b)
    ponto_b = client.post("/api/pontos", headers=b, json={"tipo": "rua_deserta", "lat": -23.56, "lng": -46.65}).json()["id"]
    client.post(f"/api/pontos/{ponto_b}/confirmar", headers=a)
    client.post(f"/api/pontos/{ponto_b}/confirmar", headers=c)
    codigo = client.post("/api/circulo/convite", headers=a).json()["codigo"]
    assert client.post("/api/circulo/entrar", headers=b, json={"codigo": codigo}).status_code == 200
    return a, a_id, b, c, ponto_a, ponto_b


def estado_publico(client, b):
    pontos = client.get(f"/api/pontos?bbox={BBOX}", headers=b).json()
    hex_ = client.get(f"/api/hexagonos/{celula(SP['lat'], SP['lng'])}").json()
    return [{k: p[k] for k in ("id", "confirmacoes", "gravidade", "confirmado")} for p in pontos], hex_


def test_exclusao_exige_auth_e_senha(client):
    assert client.request("DELETE", "/api/me", json={"senha": "x"}).status_code == 401
    assert client.delete("/api/casa").status_code == 401
    h, _ = cadastrar(client, "a@exemplo.com")
    assert client.request("DELETE", "/api/me", headers=h).status_code == 422  # sem senha no corpo


def test_senha_errada_recusa_e_nada_muda(client, banco):
    h, uid = cadastrar(client, "a@exemplo.com")
    r = client.request("DELETE", "/api/me", headers=h, json={"senha": "senha-errada-1"})
    assert r.status_code == 403
    assert client.get("/api/me", headers=h).status_code == 200
    with banco() as db:
        assert db.get(Usuario, uid) is not None


def test_senha_errada_repetida_leva_a_429(client):
    h, _ = cadastrar(client, "a@exemplo.com")
    for _ in range(5):
        client.request("DELETE", "/api/me", headers=h, json={"senha": "senha-errada-1"})
    assert client.request("DELETE", "/api/me", headers=h, json={"senha": "senha-forte-1"}).status_code == 429


def test_excluir_conta_anonimiza_e_preserva_score(client, banco):
    a, a_id, b, c, ponto_a, ponto_b = montar(client)
    antes = estado_publico(client, b)
    r = client.request("DELETE", "/api/me", headers=a, json={"senha": "senha-forte-1"})
    assert r.status_code == 204
    assert client.get("/api/me", headers=a).status_code == 401
    assert client.post("/api/auth/login", json={"email": "a@exemplo.com", "senha": "senha-forte-1"}).status_code == 401
    with banco() as db:
        assert db.get(Usuario, a_id) is None
        assert db.get(Casa, a_id) is None
        assert db.scalar(select(func.count()).select_from(MembroCirculo)) == 0
        assert db.get(Ponto, ponto_a).autor_id is None
        assert db.scalar(select(func.count()).select_from(Confirmacao).where(Confirmacao.usuario_id.is_(None))) == 1
        assert db.scalar(select(func.count()).select_from(Confirmacao).where(Confirmacao.ponto_id == ponto_b)) == 2
        assert db.scalar(select(func.count()).select_from(Usuario)) == 2  # b e c intactos
    assert estado_publico(client, b) == antes
    assert client.get("/api/circulo", headers=b).json() == []
    assert client.get("/api/me", headers=b).status_code == 200


def test_ponto_sem_autor_nao_e_meu_e_aceita_confirmacao_de_quem_nao_confirmou(client):
    a, _, b, c, ponto_a, _ = montar(client)
    client.request("DELETE", "/api/me", headers=a, json={"senha": "senha-forte-1"})
    assert all(p["meu"] is False for p in client.get(f"/api/pontos?bbox={BBOX}").json())
    assert client.post(f"/api/pontos/{ponto_a}/confirmar", headers=c).status_code == 200
    assert client.post(f"/api/pontos/{ponto_a}/confirmar", headers=b).status_code == 409  # b já tinha confirmado


def test_excluir_casa_mantem_conta(client, banco):
    a, a_id, *_ = montar(client)
    assert client.delete("/api/casa", headers=a).status_code == 204
    assert client.get("/api/casa", headers=a).status_code == 404
    assert client.get("/api/me", headers=a).json()["tem_casa"] is False
    with banco() as db:
        assert db.get(Usuario, a_id) is not None
    assert client.delete("/api/casa", headers=a).status_code == 204  # idempotente
