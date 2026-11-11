import importlib
import time

import jwt
import pytest
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import text

from zonari_api.compartilhado import config
from zonari_api.compartilhado.config import JWT_SECRET
from zonari_api.compartilhado.seguranca import ALGORITMO, criar_token, ler_token, usuario_atual
from zonari_api.identidade.infra import Usuario

DADOS = {"nome": "Ana", "email": "ana@exemplo.com", "senha": "senha-forte-1"}
SP = {"lat": -23.5505, "lng": -46.6333}


def cab(token):
    return {"Authorization": f"Bearer {token}"}


def registrar(client):
    r = client.post("/api/auth/registrar", json=DADOS)
    return r.json()["token"], r.json()["usuario"]["id"]


def definir_papel(banco, usuario_id, papel):
    with banco() as db:
        db.query(Usuario).filter(Usuario.id == usuario_id).update({"papel": papel})
        db.commit()


def test_token_sem_exp_recusado(client):
    token = jwt.encode({"sub": "1", "papel": "operador", "iat": int(time.time())}, JWT_SECRET, algorithm=ALGORITMO)
    assert ler_token(token) is None
    assert client.get("/api/me", headers=cab(token)).status_code == 401


def test_token_sem_iat_ou_sub_recusado():
    sem_iat = jwt.encode({"sub": "1", "papel": "morador", "exp": int(time.time()) + 60}, JWT_SECRET, algorithm=ALGORITMO)
    sem_sub = jwt.encode({"papel": "morador", "iat": int(time.time()), "exp": int(time.time()) + 60}, JWT_SECRET, algorithm=ALGORITMO)
    assert ler_token(sem_iat) is None
    assert ler_token(sem_sub) is None


def test_usuario_inexistente_401_em_rota_protegida(client):
    token = criar_token(999, "operador")
    r = client.post("/api/pontos", json={"tipo": "luz_apagada", "descricao": "Poste", **SP}, headers=cab(token))
    assert r.status_code == 401
    assert r.json()["detail"] == "Token inválido ou expirado."


def test_usuario_apagado_401(client, banco):
    token, uid = registrar(client)
    with banco() as db:
        db.execute(text("DELETE FROM usuarios WHERE id = :id"), {"id": uid})
        db.commit()
    assert client.get("/api/me", headers=cab(token)).status_code == 401


def test_papel_rebaixado_no_banco_vale_na_hora(client, banco):
    token, uid = registrar(client)
    definir_papel(banco, uid, "operador")
    token_op = client.post("/api/auth/login", json={"email": DADOS["email"], "senha": DADOS["senha"]}).json()["token"]
    # operador passa pela checagem (404 por ponto inexistente, não 403)
    assert client.post("/api/pontos/1/ocultar", headers=cab(token_op)).status_code != 403

    definir_papel(banco, uid, "morador")  # token antigo ainda tem papel "operador"
    assert client.post("/api/pontos/1/ocultar", headers=cab(token_op)).status_code == 403


def test_usuario_atual_usa_papel_do_banco(client, banco):
    _, uid = registrar(client)
    definir_papel(banco, uid, "operador")
    token = criar_token(uid, "morador")  # papel do token mentiroso
    with banco() as db:
        principal = usuario_atual(HTTPAuthorizationCredentials(scheme="Bearer", credentials=token), db)
    assert principal.papel == "operador"


def test_headers_de_seguranca_em_toda_resposta(client):
    r = client.get("/api/health")
    assert r.headers["Strict-Transport-Security"] == "max-age=31536000; includeSubDomains"
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert r.headers["X-Frame-Options"] == "DENY"
    assert r.headers["Referrer-Policy"] == "same-origin"
    assert r.headers["Permissions-Policy"] == "geolocation=(self), camera=(self)"
    csp = r.headers["Content-Security-Policy"]
    assert "script-src 'self'" in csp and "worker-src 'self' blob:" in csp
    for diretiva in ("default-src 'self'", "frame-ancestors 'none'", "base-uri 'self'", "form-action 'self'", "font-src 'self' data:"):
        assert diretiva in csp


def test_headers_tambem_em_404(client):
    r = client.get("/api/nao-existe")
    assert r.status_code == 404
    assert r.headers["X-Frame-Options"] == "DENY"


def test_413_por_content_length_grande(client):
    r = client.post("/api/pontos", content=b"{}", headers={"Content-Length": str(12 * 1024 * 1024), "Content-Type": "application/json"})
    assert r.status_code == 413
    assert r.headers["X-Frame-Options"] == "DENY"


def test_411_ocr_multipart_sem_content_length(client):
    def corpo():
        yield b"--x\r\n"

    r = client.post(
        "/api/casa/ocr",
        content=corpo(),
        headers={"Content-Type": "multipart/form-data; boundary=x"},
    )
    assert r.status_code == 411


def test_411_post_chunked_sem_content_length(client):
    def corpo():
        yield b'{"email": "a@x.com", "senha": "x"}'

    r = client.post("/api/auth/login", content=corpo(), headers={"Content-Type": "application/json"})
    assert r.status_code == 411
    assert r.json()["detail"] == "Envie o tamanho do corpo (Content-Length)."


def test_config_producao_e_fail_closed(monkeypatch):
    try:
        monkeypatch.delenv("ZONARI_AMBIENTE", raising=False)
        monkeypatch.setenv("DATABASE_URL", "sqlite:///./x.db")
        monkeypatch.setenv("JWT_SECRET", "x" * 40)
        importlib.reload(config)
        assert config.PRODUCAO is True  # sem ZONARI_AMBIENTE = produção (docs desligados em main)

        monkeypatch.delenv("DATABASE_URL")
        with pytest.raises(RuntimeError, match="DATABASE_URL"):
            importlib.reload(config)

        monkeypatch.setenv("DATABASE_URL", "sqlite:///./x.db")
        monkeypatch.setenv("JWT_SECRET", "curto")
        with pytest.raises(RuntimeError, match="JWT_SECRET"):
            importlib.reload(config)
    finally:
        monkeypatch.undo()
        importlib.reload(config)
    assert config.PRODUCAO is False
