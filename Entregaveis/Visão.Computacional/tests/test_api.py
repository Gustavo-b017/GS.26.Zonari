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


def test_confirmar_cep_nao_basta_logradouro_cidade_uf_coerentes():
    for extra in ({"logradouro": "Rua Inexistente Zzz", "cep": "01310-100"},   # CEP da Paulista, rua diferente
                  {"logradouro": "Rua Loefgren", "cep": "04040-030", "cidade": "Salvador", "uf": "BA"}):
        r = cli.post("/comprovantes/confirmar", json={**OK, **extra})
        assert r.status_code == 422 and r.json()["codigo"] == "endereco_nao_localizado"
    # ruído de OCR (2 letras trocadas) com CEP certo continua aceito
    r = cli.post("/comprovantes/confirmar", json={**OK, "logradouro": "Rua Oscar Frelre", "cep": "01426-001"})
    assert r.status_code == 200 and r.json()["geocodificacao"]["nivel"] == "cep+logradouro"


def test_revisao_reforcada_por_campo_vazio_ou_confianca_baixa():
    from api.main import revisao
    completo = {c: "x" for c in ("logradouro", "numero", "bairro", "cidade", "uf", "cep")}
    assert revisao(completo, 0.92)[0] is False
    ref, aviso = revisao({**completo, "bairro": ""}, 0.92)
    assert ref and "bairro" in aviso
    assert revisao(completo, 0.6)[0] is True


def test_ocr_rejeita_pixels_demais():
    import io
    from PIL import Image
    buf = io.BytesIO()
    Image.new("1", (6000, 6000), 1).save(buf, "PNG")  # ~36 Mpx, poucos KB
    r = cli.post("/comprovantes/ocr", files={"imagem": ("g.png", buf.getvalue(), "image/png")})
    assert r.status_code == 413
