from datetime import timedelta

import pytest
from sqlalchemy import select

from zonari_api.atencao import aplicacao
from zonari_api.atencao.infra import Ponto
from zonari_api.compartilhado import limite
from zonari_api.compartilhado.db import agora
from zonari_api.identidade.infra import Usuario


@pytest.fixture(autouse=True)
def _limpar_limite():
    # registrar tem limite por IP em memória; cada teste cadastra vários usuários
    limite.limpar()
    yield
    limite.limpar()

SP = {"lat": -23.5505, "lng": -46.6333}
BBOX_SP = "-46.83,-24.01,-46.36,-23.35"
BBOX_RIO = "-43.4,-23.1,-43.1,-22.8"
# 0,0002 grau de latitude ~ 22 m (dentro de 50 m); 0,0006 ~ 67 m (fora)
PERTO = 0.0002
LONGE = 0.0006


def cadastrar(client, email):
    r = client.post("/api/auth/registrar", json={"nome": "Ana", "email": email, "senha": "senha-forte-1"})
    return r.json()["token"], r.json()["usuario"]["id"]


def cab(token):
    return {"Authorization": f"Bearer {token}"}


def criar(client, token, **extra):
    return client.post("/api/pontos", json={"tipo": "luz_apagada", "descricao": "Poste apagado", **SP, **extra}, headers=cab(token))


def promover_operador(client, banco, email):
    s = banco()
    s.scalar(select(Usuario).where(Usuario.email == email)).papel = "operador"
    s.commit()
    s.close()
    r = client.post("/api/auth/login", json={"email": email, "senha": "senha-forte-1"})
    return r.json()["token"]


def test_criar_201_e_formato(client):
    token, uid = cadastrar(client, "a@exemplo.com")
    r = criar(client, token)
    assert r.status_code == 201
    corpo = r.json()
    assert set(corpo) == {"id", "tipo", "descricao", "lat", "lng", "h3", "confirmacoes", "confirmado",
                          "gravidade", "criado_em", "expira_em", "meu", "ja_confirmei", "agrupado"}
    assert corpo["meu"] is True and corpo["confirmacoes"] == 0 and corpo["confirmado"] is False
    assert corpo["gravidade"] == "baixa" and corpo["agrupado"] is False
    assert corpo["h3"]


def test_criar_recusas(client):
    token, _ = cadastrar(client, "a@exemplo.com")
    r = criar(client, token, lat=-22.9, lng=-43.2)
    assert r.status_code == 422 and r.json()["detail"] == "O local precisa estar no município de São Paulo."
    assert criar(client, token, descricao="CPF 123.456.789-09").status_code == 422
    assert criar(client, token, tipo="buraco").status_code == 422
    assert client.post("/api/pontos", json={"tipo": "outro", **SP}).status_code == 401


def test_bbox_obrigatoria_e_valida(client):
    assert client.get("/api/pontos").status_code == 422
    assert client.get("/api/pontos", params={"bbox": "1,2,3"}).status_code == 422


def test_listar_por_bbox_e_so_ativos(client, banco):
    token, _ = cadastrar(client, "a@exemplo.com")
    ponto_id = criar(client, token).json()["id"]
    ids = [p["id"] for p in client.get("/api/pontos", params={"bbox": BBOX_SP}).json()]
    assert ids == [ponto_id]
    assert client.get("/api/pontos", params={"bbox": BBOX_RIO}).json() == []

    s = banco()
    s.get(Ponto, ponto_id).expira_em = agora() - timedelta(days=1)
    s.commit()
    s.close()
    assert client.get("/api/pontos", params={"bbox": BBOX_SP}).json() == []


def test_confirmar_regras(client):
    autor, _ = cadastrar(client, "autor@exemplo.com")
    outro, _ = cadastrar(client, "outro@exemplo.com")
    ponto_id = criar(client, autor, tipo="outro").json()["id"]

    assert client.post(f"/api/pontos/{ponto_id}/confirmar", headers=cab(autor)).status_code == 409
    ok = client.post(f"/api/pontos/{ponto_id}/confirmar", headers=cab(outro))
    assert ok.status_code == 200
    assert ok.json()["confirmado"] is True and ok.json()["confirmacoes"] == 1 and ok.json()["ja_confirmei"] is True
    assert client.post(f"/api/pontos/{ponto_id}/confirmar", headers=cab(outro)).status_code == 409
    assert client.post("/api/pontos/9999/confirmar", headers=cab(outro)).status_code == 404


def test_confirmar_expirado_404(client, banco):
    autor, _ = cadastrar(client, "autor@exemplo.com")
    outro, _ = cadastrar(client, "outro@exemplo.com")
    ponto_id = criar(client, autor).json()["id"]
    s = banco()
    s.get(Ponto, ponto_id).expira_em = agora() - timedelta(minutes=1)
    s.commit()
    s.close()
    assert client.post(f"/api/pontos/{ponto_id}/confirmar", headers=cab(outro)).status_code == 404


def test_ocultar_so_operador_e_some(client, banco):
    morador, _ = cadastrar(client, "morador@exemplo.com")
    cadastrar(client, "op@exemplo.com")
    ponto_id = criar(client, morador).json()["id"]
    assert client.post(f"/api/pontos/{ponto_id}/ocultar", headers=cab(morador)).status_code == 403
    operador = promover_operador(client, banco, "op@exemplo.com")
    r = client.post(f"/api/pontos/{ponto_id}/ocultar", headers=cab(operador))
    assert r.status_code == 200 and r.json()["id"] == ponto_id
    assert client.get("/api/pontos", params={"bbox": BBOX_SP}).json() == []


def test_agrupa_mesmo_tipo_a_menos_de_50m(client):
    autor, _ = cadastrar(client, "autor@exemplo.com")
    outro, _ = cadastrar(client, "outro@exemplo.com")
    original = criar(client, autor).json()
    r = criar(client, outro, lat=SP["lat"] + PERTO)
    assert r.status_code == 200
    assert r.json()["id"] == original["id"] and r.json()["agrupado"] is True
    assert r.json()["confirmacoes"] == 1 and r.json()["gravidade"] == "media"
    assert len(client.get("/api/pontos", params={"bbox": BBOX_SP}).json()) == 1


def test_nao_agrupa_tipo_diferente_nem_a_60m(client):
    autor, _ = cadastrar(client, "autor@exemplo.com")
    outro, _ = cadastrar(client, "outro@exemplo.com")
    original = criar(client, autor).json()
    outro_tipo = criar(client, outro, tipo="outro", lat=SP["lat"] + PERTO)
    assert outro_tipo.status_code == 201 and outro_tipo.json()["id"] != original["id"]
    longe = criar(client, outro, lat=SP["lat"] + LONGE)
    assert longe.status_code == 201 and longe.json()["agrupado"] is False


def test_409_autor_e_quem_ja_confirmou_ao_relatar(client):
    autor, _ = cadastrar(client, "autor@exemplo.com")
    outro, _ = cadastrar(client, "outro@exemplo.com")
    criar(client, autor)
    r = criar(client, autor, lat=SP["lat"] + PERTO)
    assert r.status_code == 409 and r.json()["detail"] == "Você já relatou isto aqui."
    assert criar(client, outro, lat=SP["lat"] + PERTO).status_code == 200
    r = criar(client, outro, lat=SP["lat"] + PERTO / 2)
    assert r.status_code == 409 and r.json()["detail"] == "Você já relatou isto aqui."


def test_gravidade_alta_com_tres_confirmacoes(client):
    autor, _ = cadastrar(client, "autor@exemplo.com")
    criar(client, autor)
    for i in range(3):
        token, _ = cadastrar(client, f"v{i}@exemplo.com")
        r = criar(client, token, lat=SP["lat"] + PERTO)
    assert r.json()["confirmacoes"] == 3 and r.json()["gravidade"] == "alta"


def test_ocultar_ja_oculto_ou_expirado_404(client, banco):
    morador, _ = cadastrar(client, "morador@exemplo.com")
    cadastrar(client, "op@exemplo.com")
    operador = promover_operador(client, banco, "op@exemplo.com")
    ja_oculto = criar(client, morador).json()["id"]
    assert client.post(f"/api/pontos/{ja_oculto}/ocultar", headers=cab(operador)).status_code == 200
    assert client.post(f"/api/pontos/{ja_oculto}/ocultar", headers=cab(operador)).status_code == 404

    expirado = criar(client, morador, tipo="outro").json()["id"]
    s = banco()
    s.get(Ponto, expirado).expira_em = agora() - timedelta(minutes=1)
    s.commit()
    s.close()
    assert client.post(f"/api/pontos/{expirado}/ocultar", headers=cab(operador)).status_code == 404


def test_listar_token_opcional(client):
    autor, _ = cadastrar(client, "autor@exemplo.com")
    outro, _ = cadastrar(client, "outro@exemplo.com")
    criar(client, autor)
    client.post(f"/api/pontos/{client.get('/api/pontos', params={'bbox': BBOX_SP}).json()[0]['id']}/confirmar", headers=cab(outro))

    anonimo = client.get("/api/pontos", params={"bbox": BBOX_SP}).json()[0]
    assert anonimo["meu"] is False and anonimo["ja_confirmei"] is False

    do_autor = client.get("/api/pontos", params={"bbox": BBOX_SP}, headers=cab(autor)).json()[0]
    assert do_autor["meu"] is True and do_autor["ja_confirmei"] is False

    do_outro = client.get("/api/pontos", params={"bbox": BBOX_SP}, headers=cab(outro)).json()[0]
    assert do_outro["meu"] is False and do_outro["ja_confirmei"] is True

    invalido = client.get("/api/pontos", params={"bbox": BBOX_SP}, headers=cab("lixo"))
    assert invalido.status_code == 200 and invalido.json()[0]["meu"] is False


def test_portas_score_e_hex(client, banco):
    autor, _ = cadastrar(client, "autor@exemplo.com")
    outro, outro_id = cadastrar(client, "outro@exemplo.com")
    confirmado = criar(client, autor).json()
    criar(client, autor, tipo="rua_deserta")  # sem confirmação: não entra no score
    client.post(f"/api/pontos/{confirmado['id']}/confirmar", headers=cab(outro))

    s = banco()
    assert aplicacao.confirmados_ativos_por_h3(s) == {confirmado["h3"]: 1}
    assert aplicacao.confirmados_ativos_por_h3(s, [confirmado["h3"]]) == {confirmado["h3"]: 1}
    assert aplicacao.confirmados_ativos_por_h3(s, ["h3_inexistente"]) == {}
    do_hex = aplicacao.pontos_do_hex(s, confirmado["h3"], outro_id)
    s.close()
    marcado = [p for p in do_hex if p["id"] == confirmado["id"]][0]
    assert marcado["ja_confirmei"] is True and marcado["meu"] is False and marcado["confirmado"] is True


def test_datas_saem_em_utc_com_fuso(client, banco):
    token, _ = cadastrar(client, "a@exemplo.com")
    corpo = criar(client, token).json()
    assert corpo["criado_em"].endswith("+00:00") and corpo["expira_em"].endswith("+00:00")
    s = banco()
    do_hex = aplicacao.pontos_do_hex(s, corpo["h3"], None)
    s.close()
    assert do_hex[0]["criado_em"].endswith("+00:00") and do_hex[0]["expira_em"].endswith("+00:00")
