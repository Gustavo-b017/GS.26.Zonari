"""Peso de morador verificado: regra pura e integração (sqlite) entre atencao, moradia e territorio."""
import h3 as h3_lib
import pytest

from zonari_api.atencao import aplicacao as atencao_app
from zonari_api.compartilhado.geo import celula
from zonari_api.moradia.infra import Casa
from zonari_api.territorio import aplicacao, dominio
from zonari_api.territorio.infra import Hexagono

SP = {"lat": -23.5505, "lng": -46.6333}
H = celula(SP["lat"], SP["lng"])
VIZINHO = sorted(h3_lib.grid_ring(H, 1))[0]
LONGE = sorted(h3_lib.grid_ring(H, 2))[0]


def test_score_com_e_sem_morador():
    assert dominio.score(0.5, 1) == 0.58
    assert dominio.score(0.5, 1, 1) == 0.62
    assert dominio.score(0.5, 3, 1) == 0.5 + 0.08 * 2 + 0.12
    assert dominio.score(0.5, 2, 5) == 0.74  # com_morador acima de confirmados é limitado


def test_score_limite_e_arredondamento():
    assert dominio.score(0.95, 1, 1) == 1.0
    assert dominio.score(0.3333, 1, 1) == 0.4533
    assert dominio.score(0.0, 0, 0) == 0.0


@pytest.mark.parametrize("origem,esperado", [
    ("ocr_confirmado", True), ("ocr_corrigido", True), ("digitado", False), ("manual", False), (None, False),
])
def test_elegibilidade_por_origem(origem, esperado):
    assert dominio.morador_verificado(origem, H, H) is esperado


def test_elegibilidade_por_raio():
    assert dominio.morador_verificado("ocr_confirmado", VIZINHO, H)
    assert not dominio.morador_verificado("ocr_confirmado", LONGE, H)
    assert not dominio.morador_verificado("ocr_confirmado", None, H)


def _usuario(client, email):
    r = client.post("/api/auth/registrar", json={"nome": "Ana", "email": email, "senha": "senha-forte-1"})
    return {"Authorization": f"Bearer {r.json()['token']}"}, r.json()["usuario"]["id"]


def _casa(banco, uid, origem, h3):
    with banco() as db:
        db.add(Casa(usuario_id=uid, lat=0, lng=0, h3=h3, origem=origem))
        db.commit()


@pytest.fixture
def cenario(client, banco):
    with banco() as db:
        db.add(Hexagono(h3=H, score_base=0.5))
        db.commit()
    autor, autor_id = _usuario(client, "autor@exemplo.com")
    conf, conf_id = _usuario(client, "conf@exemplo.com")
    ponto = client.post("/api/pontos", json={"tipo": "luz_apagada", **SP}, headers=autor).json()
    return {"client": client, "banco": banco, "conf": conf, "ponto": ponto["id"], "autor_id": autor_id, "conf_id": conf_id}


def _confirmar(c):
    c["client"].post(f"/api/pontos/{c['ponto']}/confirmar", headers=c["conf"])


def _scores(c):
    mapa = {x["h3"]: x["score"] for x in c["client"].get("/api/hexagonos").json()}[H]
    return mapa, c["client"].get(f"/api/hexagonos/{H}").json()["score"]


@pytest.mark.parametrize("quem,origem,h3,esperado", [
    ("conf_id", "ocr_confirmado", VIZINHO, 0.62),
    ("conf_id", "ocr_corrigido", H, 0.62),
    ("conf_id", "digitado", H, 0.58),
    ("conf_id", "manual", H, 0.58),
    ("conf_id", "ocr_confirmado", LONGE, 0.58),
    ("autor_id", "ocr_confirmado", VIZINHO, 0.62),
])
def test_ponto_confirmado_vale_pelo_morador(cenario, quem, origem, h3, esperado):
    _casa(cenario["banco"], cenario[quem], origem, h3)
    _confirmar(cenario)
    mapa, detalhe = _scores(cenario)
    assert mapa == detalhe == esperado  # mapa e detalhe usam a mesma regra


def test_ponto_conta_uma_vez_com_autor_e_confirmador_verificados(cenario):
    _casa(cenario["banco"], cenario["autor_id"], "ocr_confirmado", H)
    _casa(cenario["banco"], cenario["conf_id"], "ocr_confirmado", H)
    _confirmar(cenario)
    assert _scores(cenario) == (0.62, 0.62)


def test_sem_casa_peso_normal(cenario):
    _confirmar(cenario)
    assert _scores(cenario) == (0.58, 0.58)


def test_anonimizado_nao_quebra(cenario):
    _confirmar(cenario)
    with cenario["banco"]() as db:
        atencao_app.anonimizar_do_usuario(db, cenario["autor_id"])
        atencao_app.anonimizar_do_usuario(db, cenario["conf_id"])
        db.commit()
        assert atencao_app.confirmados_com_morador_por_h3(db) == {H: (1, 0)}
    assert _scores(cenario) == (0.58, 0.58)


def test_porta_vazia_e_filtro_por_h3(cenario):
    with cenario["banco"]() as db:
        assert atencao_app.confirmados_com_morador_por_h3(db) == {}
    _casa(cenario["banco"], cenario["conf_id"], "ocr_confirmado", H)
    _confirmar(cenario)
    with cenario["banco"]() as db:
        assert atencao_app.confirmados_com_morador_por_h3(db, [H]) == {H: (1, 1)}
        assert atencao_app.confirmados_com_morador_por_h3(db, [LONGE]) == {}
        assert aplicacao.score_de(db, H)[0] == 0.62
