from fastapi.testclient import TestClient

from api.main import app

cli = TestClient(app)
OK = {"logradouro": "Rua Oscar Freire", "numero": "123", "cidade": "São Paulo", "uf": "sp", "cep": "01426001"}


def test_health_e_pagina():
    assert cli.get("/health").json() == {"status": "ok"}
    assert "Comprovante de residência" in cli.get("/").text


def test_ocr_upload(mini_dataset):
    pasta, gab = mini_dataset
    with open(pasta / gab["claro"]["arquivo"], "rb") as f:
        r = cli.post("/comprovantes/ocr", files={"imagem": ("foto.jpg", f, "image/jpeg")})
    j = r.json()
    assert r.status_code == 200 and j["empresa"] == "claro" and j["endereco_titular"]["cep"] == gab["claro"]["titular"]["cep"]
    assert j["imagem_corrigida_base64"] and "texto_bruto" not in j and "aviso" in j


def test_ocr_rejeita_nao_imagem():
    r = cli.post("/comprovantes/ocr", files={"imagem": ("x.txt", b"nao sou imagem", "text/plain")})
    assert r.status_code == 422


def test_confirmar_gera_h3():
    r = cli.post("/comprovantes/confirmar", json={**OK, "origem": "ocr_corrigido"})
    j = r.json()
    assert r.status_code == 200 and len(j["h3_index"]) == 15 and j["h3_resolucao"] == 9
    assert j["endereco"]["cep"] == "01426-001" and len(j["hexagono"]) == 6


def test_confirmar_rejeita_invalido_e_nao_localizado():
    assert cli.post("/comprovantes/confirmar", json={**OK, "cep": "12"}).status_code == 422
    r = cli.post("/comprovantes/confirmar", json={**OK, "logradouro": "Rua Zzz Qqq", "cep": "99999-999"})
    assert r.status_code == 422 and r.json()["codigo"] == "endereco_nao_localizado"
