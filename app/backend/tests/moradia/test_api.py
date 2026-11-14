import os
import shutil
import struct
import sys
import types
from pathlib import Path

import pytest

from zonari_api.compartilhado.geo import celula
from zonari_api.moradia import infra

ENDERECO = {"logradouro": "Rua Teste", "numero": "100", "bairro": "Centro", "cidade": "São Paulo", "uf": "sp",
            "cep": "01001000"}
SP = (-23.5505, -46.6333)
AMOSTRA = Path(__file__).resolve().parents[4] / "Entregaveis" / "Visão.Computacional" / "dataset" / "amostra"


def _token(client, email="ana@exemplo.com"):
    r = client.post("/api/auth/registrar", json={"nome": "Ana", "email": email, "senha": "senha-forte-1"})
    return {"Authorization": f"Bearer {r.json()['token']}"}


@pytest.fixture
def territorio(monkeypatch):
    """Stub do score: territorio.aplicacao ainda pode não existir; o módulo é injetado só durante o teste."""
    modulo = types.ModuleType("zonari_api.territorio.aplicacao")
    modulo.score_de = lambda db, h3: (0.95, "elevado")
    monkeypatch.setitem(sys.modules, "zonari_api.territorio.aplicacao", modulo)


@pytest.fixture
def localiza(monkeypatch):
    """Adaptador da Visão mockado: geocodificação devolve SP por padrão."""
    resposta = {"valor": {"lat": SP[0], "lng": SP[1], "fonte": "tabela_local", "nivel": "cep+logradouro"}}
    monkeypatch.setattr(infra, "localizar", lambda endereco: resposta["valor"])
    return resposta


def test_ocr_sem_token_401(client):
    r = client.post("/api/casa/ocr", files={"imagem": ("a.jpg", b"x", "image/jpeg")})
    assert r.status_code == 401


def test_ocr_imagem_grande_413_sem_chamar_visao(client):
    r = client.post("/api/casa/ocr", headers=_token(client),
                    files={"imagem": ("a.jpg", b"0" * (10 * 1024 * 1024 + 1), "image/jpeg")})
    assert r.status_code == 413


def _png(largura, altura):
    """Cabeçalho PNG mínimo: assinatura + IHDR. Só o cabeçalho é lido antes do decode."""
    return b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\x0dIHDR" + struct.pack(">II", largura, altura) + b"\x08\x02\x00\x00\x00" + b"\x00" * 16


def _jpeg(largura, altura):
    """JPEG mínimo: SOI + APP0 vazio + SOF0 com dimensões."""
    return (b"\xff\xd8" + b"\xff\xe0\x00\x02" + b"\xff\xc0\x00\x11\x08" + struct.pack(">HH", altura, largura)
            + b"\x03" + b"\x00" * 20)


def test_dimensoes_le_cabecalho_png_e_jpeg():
    assert infra._dimensoes(_png(640, 480)) == (640, 480)
    assert infra._dimensoes(_jpeg(640, 480)) == (640, 480)
    assert infra._dimensoes(b"nao-e-imagem") is None


def test_ocr_mais_de_25_megapixels_422_sem_decodificar(client):
    h = _token(client)
    for dados in (_png(6000, 5000), _jpeg(5001, 5000)):  # 30 MP e 25,005 MP
        r = client.post("/api/casa/ocr", headers=h, files={"imagem": ("a.jpg", dados, "image/jpeg")})
        assert r.status_code == 422
        assert r.json()["detail"] == "Imagem grande demais (máx. 25 MP)"


def test_ocr_imagem_invalida_422(client):
    r = client.post("/api/casa/ocr", headers=_token(client), files={"imagem": ("a.jpg", b"nao-e-imagem", "image/jpeg")})
    assert r.status_code == 422
    assert "imagem válida" in r.json()["detail"]


def test_ocr_devolve_saida_do_adaptador(client, monkeypatch):
    saida = {"empresa": "enel", "endereco_titular": ENDERECO, "confianca_endereco": 0.9,
             "revisao_reforcada": False, "aviso": "x"}
    monkeypatch.setattr(infra, "ler_comprovante", lambda dados: dict(saida))
    r = client.post("/api/casa/ocr", headers=_token(client), files={"imagem": ("a.jpg", b"qualquer", "image/jpeg")})
    assert r.status_code == 200
    assert r.json()["empresa"] == "enel"


def test_confirmar_grava_casa_e_reflete_no_login(client, banco, territorio, localiza):
    h = _token(client)
    r = client.post("/api/casa/confirmar", headers=h, json={"endereco": ENDERECO, "origem": "ocr_corrigido"})
    assert r.status_code == 200
    casa = r.json()
    assert casa == {"lat": SP[0], "lng": SP[1], "h3": celula(*SP), "nivel": "elevado", "score": 0.95,
                    "origem": "ocr_corrigido"}
    assert client.get("/api/casa", headers=h).json() == casa
    login = client.post("/api/auth/login", json={"email": "ana@exemplo.com", "senha": "senha-forte-1"})
    assert login.json()["usuario"]["tem_casa"] is True


def test_confirmar_endereco_invalido_422_com_codigo(client, territorio, localiza):
    r = client.post("/api/casa/confirmar", headers=_token(client),
                    json={"endereco": {**ENDERECO, "uf": "XX", "cep": "123"}})
    assert r.status_code == 422
    assert r.json()["codigo"] == "endereco_invalido"
    assert "UF inválida" in r.json()["erros"]


def test_confirmar_nao_localizado_422(client, territorio, localiza):
    localiza["valor"] = None
    r = client.post("/api/casa/confirmar", headers=_token(client), json={"endereco": ENDERECO})
    assert r.status_code == 422
    assert r.json()["codigo"] == "endereco_nao_localizado"


def test_confirmar_fora_de_sp_vira_nao_localizado(client, territorio, localiza):
    localiza["valor"] = {"lat": -22.9, "lng": -43.2}
    r = client.post("/api/casa/confirmar", headers=_token(client), json={"endereco": ENDERECO})
    assert r.json()["codigo"] == "endereco_nao_localizado"


def test_confirmar_digitado_grava_origem_digitado(client, territorio, localiza):
    h = _token(client)
    r = client.post("/api/casa/confirmar", headers=h, json={"endereco": ENDERECO, "origem": "digitado"})
    assert r.status_code == 200
    assert r.json()["origem"] == "digitado"
    assert client.get("/api/casa", headers=h).json()["origem"] == "digitado"


def test_confirmar_digitado_passa_pela_validacao(client, territorio, localiza):
    localiza["valor"] = None
    r = client.post("/api/casa/confirmar", headers=_token(client), json={"endereco": ENDERECO, "origem": "digitado"})
    assert r.status_code == 422
    assert r.json()["codigo"] == "endereco_nao_localizado"


def test_confirmar_origem_invalida_422(client, territorio, localiza):
    r = client.post("/api/casa/confirmar", headers=_token(client), json={"endereco": ENDERECO, "origem": "manual"})
    assert r.status_code == 422


def test_manual_grava_pin(client, territorio):
    h = _token(client)
    r = client.post("/api/casa/manual", headers=h, json={"lat": SP[0], "lng": SP[1]})
    assert r.status_code == 200
    assert r.json()["origem"] == "manual"
    assert r.json()["h3"] == celula(*SP)


def test_manual_fora_de_sp_422(client, territorio):
    r = client.post("/api/casa/manual", headers=_token(client), json={"lat": -22.9, "lng": -43.2})
    assert r.status_code == 422
    assert r.json()["codigo"] == "coordenada_fora_de_sp"


def test_get_casa_404_quando_nao_tem(client, territorio):
    assert client.get("/api/casa", headers=_token(client)).status_code == 404


def test_casa_visivel_so_ao_proprio_usuario(client, territorio):
    ana = _token(client, "ana@exemplo.com")
    bruno = _token(client, "bruno@exemplo.com")
    client.post("/api/casa/manual", headers=ana, json={"lat": SP[0], "lng": SP[1]})
    assert client.get("/api/casa", headers=bruno).status_code == 404


def _tesseract_disponivel() -> bool:
    return bool(shutil.which("tesseract") or os.path.exists(os.path.join(os.environ.get("ProgramFiles", ""), "Tesseract-OCR", "tesseract.exe")))


@pytest.mark.skipif(not _tesseract_disponivel() or not (AMOSTRA / "enel_00_leve.jpg").exists(),
                    reason="Tesseract ou imagem de amostra da Visão ausente")
def test_ocr_real_com_amostra(client):
    r = client.post("/api/casa/ocr", headers=_token(client),
                    files={"imagem": ("enel.jpg", (AMOSTRA / "enel_00_leve.jpg").read_bytes(), "image/jpeg")})
    assert r.status_code == 200
    corpo = r.json()
    assert "endereco_titular" in corpo and "imagem_corrigida_base64" in corpo
    assert "texto_bruto" not in corpo
