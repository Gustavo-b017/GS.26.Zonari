from pathlib import Path

import h3 as h3_lib
import pytest

from zonari_api.territorio import aplicacao
from zonari_api.territorio.infra import Hexagono

SEED = Path(__file__).resolve().parents[2] / "seed" / "hexagonos.csv"
A = "89a81000317ffff"  # semente, base 0.8349, furto 2
B = "89a81000817ffff"  # semente, base 0.4
D = "89a81000999ffff"  # semente, base 0 (fora da lista)
C = "89a81000853ffff"  # sem semente: só pontos confirmados


@pytest.fixture
def semente(banco):
    with banco() as db:
        db.add_all(
            [
                Hexagono(h3=A, score_base=0.8349, bos_12m=1, bos_furto=2, bairro="CIDADE ADEMAR"),
                Hexagono(h3=B, score_base=0.4, bos_12m=0),
                Hexagono(h3=D, score_base=0.0),
            ]
        )
        db.commit()


@pytest.fixture
def atencao(monkeypatch):
    from zonari_api.atencao import aplicacao as atencao_app

    dados = {"confirmados": {}, "pontos": {}, "usuarios": [], "h3s": []}

    def confirmados(db, h3s=None):
        dados["h3s"].append(h3s)
        return {h: n for h, n in dados["confirmados"].items() if h3s is None or h in h3s}

    def pontos(db, h3, usuario_id):
        dados["usuarios"].append(usuario_id)
        return list(dados["pontos"].get(h3, []))

    def com_morador(db, h3s=None):
        return {h: (n, 0) for h, n in confirmados(db, h3s).items()}

    monkeypatch.setattr(atencao_app, "confirmados_com_morador_por_h3", com_morador)
    monkeypatch.setattr(atencao_app, "pontos_do_hex", pontos)
    return dados


def test_listar_semente_com_score_e_pontos_so_confirmados(client, semente, atencao):
    atencao["confirmados"] = {A: 1, C: 2}
    r = client.get("/api/hexagonos")
    assert r.status_code == 200
    por_h3 = {x["h3"]: x for x in r.json()}
    assert set(por_h3) == {A, B, C}  # D tem score 0 e fica fora
    assert por_h3[A] == {"h3": A, "score": 0.9149, "nivel": "elevado", "bos_12m": 1, "pontos_ativos": 1, "estimado": False}
    assert por_h3[B]["nivel"] == "baixo"
    assert por_h3[C]["score"] == 0.16


def test_detalhe_hexagono_da_semente(client, semente, atencao):
    r = client.get(f"/api/hexagonos/{A}")
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["score"] == 0.8349
    assert corpo["nivel"] == "moderado"
    assert corpo["bos_por_categoria"] == {"furto": 2, "roubo": 0, "contra_pessoa": 0, "outros": 0}
    assert corpo["bairro"] == "CIDADE ADEMAR"
    assert corpo["pontos"] == []


def test_detalhe_so_pontos_sem_semente(client, semente, atencao):
    atencao["confirmados"] = {C: 2}
    atencao["pontos"] = {C: [{"id": 7, "tipo": "rua_deserta"}]}
    corpo = client.get(f"/api/hexagonos/{C}").json()
    assert corpo["score"] == 0.16
    assert corpo["bairro"] is None
    assert corpo["bos_12m"] == 0
    assert corpo["pontos"] == [{"id": 7, "tipo": "rua_deserta"}]


def test_detalhe_inexistente_sem_pontos_404(client, semente, atencao):
    assert client.get("/api/hexagonos/89a81000111ffff").status_code == 404


def test_detalhe_celula_valida_fora_da_semente_200_vazio(client, semente, atencao):
    vazia = "89a8100c067ffff"  # célula res 9 válida, sem linha na tabela e sem pontos
    r = client.get(f"/api/hexagonos/{vazia}")
    assert r.status_code == 200
    assert r.json() == {
        "h3": vazia, "score": 0.0, "nivel": "baixo", "bos_12m": 0,
        "bos_por_categoria": {"furto": 0, "roubo": 0, "contra_pessoa": 0, "outros": 0},
        "bairro": None, "pontos": [], "estimado": False,
    }


def test_detalhe_outra_resolucao_404(client, semente, atencao):
    assert client.get("/api/hexagonos/88a8100c07fffff").status_code == 404


def test_h3_invalido_422(client, semente, atencao):
    r = client.get("/api/hexagonos/xyz")
    assert r.status_code == 422
    assert r.json() == {"detail": "Hexágono inválido."}


def test_detalhe_token_ausente_ou_invalido_nao_e_erro(client, semente, atencao):
    assert client.get(f"/api/hexagonos/{A}").status_code == 200
    assert client.get(f"/api/hexagonos/{A}", headers={"Authorization": "Bearer lixo"}).status_code == 200
    assert atencao["usuarios"] == [None, None]


def test_detalhe_com_token_passa_usuario_para_pontos(client, semente, atencao):
    token = client.post(
        "/api/auth/registrar", json={"nome": "Ana", "email": "ana@exemplo.com", "senha": "senha-forte-1"}
    ).json()["token"]
    client.get(f"/api/hexagonos/{A}", headers={"Authorization": f"Bearer {token}"})
    assert atencao["usuarios"] == [1]


def test_carregar_semente_idempotente(banco):
    with banco() as db:
        n = len(SEED.read_text(encoding="utf-8-sig").splitlines()) - 1  # linhas do CSV, sem o cabeçalho
        assert aplicacao.carregar_semente(db, SEED) == n
        assert aplicacao.carregar_semente(db, SEED) == n
        assert db.query(Hexagono).count() == n
        assert db.get(Hexagono, A).score_base == 0.7055


CABECALHO = "h3,score,nivel_atencao,bos_12m,bos_furto,bos_roubo,bos_contra_pessoa,bos_outros,total_relatos,bairro\n"


def test_carregar_semente_segunda_carga_atualiza_sem_duplicar(banco, tmp_path):
    csv_arq = tmp_path / "semente.csv"
    csv_arq.write_text(CABECALHO + f"{A},0.5,baixo,1,0,0,0,1,0,CENTRO\n{B},0.1,baixo,0,0,0,0,0,0,\n", encoding="utf-8")
    with banco() as db:
        assert aplicacao.carregar_semente(db, csv_arq) == 2
        csv_arq.write_text(CABECALHO + f"{A},0.7,baixo,3,1,1,0,1,0,CENTRO\n", encoding="utf-8")
        assert aplicacao.carregar_semente(db, csv_arq) == 1
        assert db.query(Hexagono).count() == 2
        atualizado = db.get(Hexagono, A)
        assert atualizado.score_base == 0.7
        assert atualizado.bos_12m == 3
        assert db.get(Hexagono, B).score_base == 0.1  # fora do CSV da 2ª carga: mantido


def test_score_de_consulta_so_o_hexagono(banco, atencao):
    with banco() as db:
        db.add(Hexagono(h3=A, score_base=0.5))
        db.commit()
        atencao["confirmados"] = {A: 1, C: 2}
        assert aplicacao.score_de(db, A) == (0.58, "moderado")
    assert atencao["h3s"][-1] == [A]


# Estimativa pela vizinhança: X é uma célula sem semente cujo anel tem 3 vizinhos com dados (0.3, 0.6, 0.9).
X = "89a8100c067ffff"
VIZ = h3_lib.grid_ring(X, 1)


@pytest.fixture
def anel(banco):
    with banco() as db:
        db.add_all([Hexagono(h3=h, score_base=b) for h, b in zip(VIZ, (0.3, 0.6, 0.9))])
        db.commit()


def test_listar_inclui_estimado_com_media_e_flag(client, anel, atencao):
    por_h3 = {x["h3"]: x for x in client.get("/api/hexagonos").json()}
    assert por_h3[X] == {"h3": X, "score": 0.6, "nivel": "moderado", "bos_12m": 0, "pontos_ativos": 0, "estimado": True}
    assert all(not por_h3[h]["estimado"] for h in VIZ[:3])


def test_estimativa_nao_propaga(client, anel, atencao):
    estimados = {x["h3"] for x in client.get("/api/hexagonos").json() if x["estimado"]}
    assert X in estimados
    # nenhum estimado nasce de outra estimativa: cada um tem >= 3 vizinhos da semente
    semente = set(VIZ[:3])
    assert all(len(semente & set(h3_lib.grid_ring(h, 1))) >= 3 for h in estimados)


def test_detalhe_estimado_usa_media_e_pontos_proprios(client, anel, atencao):
    atencao["confirmados"] = {X: 1}
    corpo = client.get(f"/api/hexagonos/{X}").json()
    assert corpo["estimado"] is True
    assert corpo["score"] == 0.68
    assert corpo["nivel"] == "moderado"
    assert corpo["bairro"] is None and corpo["bos_12m"] == 0


def test_detalhe_semente_nao_e_estimado(client, anel, atencao):
    assert client.get(f"/api/hexagonos/{VIZ[0]}").json()["estimado"] is False


def test_score_de_celula_estimada_bate_com_detalhe(banco, anel, atencao):
    atencao["confirmados"] = {X: 1}
    with banco() as db:
        assert aplicacao.score_de(db, X) == (0.68, "moderado")
