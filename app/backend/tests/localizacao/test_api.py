from datetime import timedelta

import pytest

from zonari_api.compartilhado.db import agora
from zonari_api.localizacao.dominio import TTL
from zonari_api.localizacao.infra import CompartilhamentoPosicao, PosicaoAoVivo

SENHA = "senha-forte-1"
POS = {"lat": -23.5, "lng": -46.6}


def cadastrar(client, nome, email):
    r = client.post("/api/auth/registrar", json={"nome": nome, "email": email, "senha": SENHA}).json()
    return {"Authorization": f"Bearer {r['token']}"}, r["usuario"]["id"]


def vincular(client, dono, entrante):
    codigo = client.post("/api/circulo/convite", headers=dono).json()["codigo"]
    assert client.post("/api/circulo/entrar", json={"codigo": codigo}, headers=entrante).status_code == 200


def compartilhar(client, cab, ids):
    return client.put("/api/localizacao/compartilhamento", json={"membro_ids": ids}, headers=cab)


@pytest.fixture
def trio(client):
    """Ana e Bia e Cris; Ana está no círculo de Bia e de Cris (Bia e Cris não se conhecem)."""
    ana, ida = cadastrar(client, "Ana", "ana@x.com")
    bia, idb = cadastrar(client, "Bia", "bia@x.com")
    cris, idc = cadastrar(client, "Cris", "cris@x.com")
    vincular(client, ana, bia)
    vincular(client, ana, cris)
    return (ana, ida), (bia, idb), (cris, idc)


@pytest.mark.parametrize("metodo,rota", [
    ("get", "/api/localizacao/compartilhamento"), ("put", "/api/localizacao/compartilhamento"),
    ("put", "/api/localizacao/posicao"), ("get", "/api/localizacao/membros"),
])
def test_exige_token(client, metodo, rota):
    assert client.request(metodo.upper(), rota, json={}).status_code == 401


def test_posicao_sem_compartilhar_409(client, trio):
    (ana, _), *_ = trio
    assert client.put("/api/localizacao/posicao", json=POS, headers=ana).status_code == 409


def test_id_fora_do_circulo_422_sem_gravar(client, trio):
    (ana, _), (bia, idb), (cris, idc) = trio
    assert compartilhar(client, ana, [idb, 9999]).status_code == 422
    assert compartilhar(client, bia, [idc]).status_code == 422  # Cris não é do círculo da Bia
    assert client.get("/api/localizacao/compartilhamento", headers=ana).json() == {"membro_ids": []}


def test_compartilhamento_dedup_e_ordenado(client, trio):
    (ana, _), (_, idb), (_, idc) = trio
    assert compartilhar(client, ana, [idc, idb, idc]).json() == {"membro_ids": [idb, idc]}
    assert client.get("/api/localizacao/compartilhamento", headers=ana).json() == {"membro_ids": [idb, idc]}


def test_maximo_50_ids_422(client, trio):
    (ana, _), *_ = trio
    assert compartilhar(client, ana, list(range(1000, 1051))).status_code == 422


def test_membro_autorizado_ve_e_nao_autorizado_nao(client, trio):
    (ana, ida), (bia, _), (cris, _) = trio
    _, idb = trio[1]
    compartilhar(client, ana, [idb])
    assert client.put("/api/localizacao/posicao", json=POS, headers=ana).status_code == 204

    visto = client.get("/api/localizacao/membros", headers=bia).json()
    assert len(visto) == 1
    assert visto[0]["usuario_id"] == ida and visto[0]["nome"] == "Ana"
    assert (visto[0]["lat"], visto[0]["lng"]) == (POS["lat"], POS["lng"])
    assert visto[0]["atualizada_em"].endswith("+00:00")
    assert "h3" not in visto[0]
    assert client.get("/api/localizacao/membros", headers=cris).json() == []  # do círculo, mas não autorizado
    assert client.get("/api/localizacao/membros", headers=ana).json() == []  # não vê a si mesma


def test_nao_membro_nao_ve_mesmo_com_compartilhamento_orfao(client, banco, trio):
    (ana, ida), (_, idb), _ = trio
    estranho, _ = cadastrar(client, "Eve", "eve@x.com")
    _, ide = cadastrar(client, "Zed", "zed@x.com")
    with banco() as db:  # linha órfã forçada: Ana "compartilha" com quem não é do círculo
        db.add_all([CompartilhamentoPosicao(usuario_id=ida, membro_id=ide),
                    PosicaoAoVivo(usuario_id=ida, lat=1, lng=1, atualizada_em=agora())])
        db.commit()
    assert client.get("/api/localizacao/membros", headers=estranho).json() == []


def test_remover_do_circulo_corta_acesso_e_esquece_vinculo(client, banco, trio):
    (ana, ida), (bia, idb), (_, idc) = trio
    compartilhar(client, ana, [idb])
    client.put("/api/localizacao/posicao", json=POS, headers=ana)
    assert len(client.get("/api/localizacao/membros", headers=bia).json()) == 1

    assert client.delete(f"/api/circulo/{ida}", headers=bia).status_code == 204
    assert client.get("/api/localizacao/membros", headers=bia).json() == []
    assert client.get("/api/localizacao/compartilhamento", headers=ana).json() == {"membro_ids": []}
    with banco() as db:  # sem destinatário, a posição some
        assert db.get(PosicaoAoVivo, ida) is None


def test_remover_mantem_posicao_se_resta_destinatario(client, banco, trio):
    (ana, ida), (bia, idb), (cris, idc) = trio
    compartilhar(client, ana, [idb, idc])
    client.put("/api/localizacao/posicao", json=POS, headers=ana)
    client.delete(f"/api/circulo/{ida}", headers=bia)
    assert client.get("/api/localizacao/compartilhamento", headers=ana).json() == {"membro_ids": [idc]}
    assert len(client.get("/api/localizacao/membros", headers=cris).json()) == 1


def test_posicao_vencida_nao_aparece_e_e_purgada(client, banco, trio):
    (ana, ida), (bia, idb), _ = trio
    compartilhar(client, ana, [idb])
    client.put("/api/localizacao/posicao", json=POS, headers=ana)
    with banco() as db:
        db.get(PosicaoAoVivo, ida).atualizada_em = agora() - TTL - timedelta(seconds=5)
        db.commit()
    assert client.get("/api/localizacao/membros", headers=bia).json() == []
    with banco() as db:
        assert db.get(PosicaoAoVivo, ida) is None


def test_put_posicao_purga_vencida_de_outro_usuario(client, banco, trio):
    (ana, ida), (bia, idb), _ = trio
    compartilhar(client, ana, [idb])
    client.put("/api/localizacao/posicao", json=POS, headers=ana)
    compartilhar(client, bia, [ida])
    with banco() as db:
        db.get(PosicaoAoVivo, ida).atualizada_em = agora() - TTL - timedelta(seconds=5)
        db.commit()
    assert client.put("/api/localizacao/posicao", json=POS, headers=bia).status_code == 204
    with banco() as db:
        assert db.get(PosicaoAoVivo, ida) is None


def test_entrar_apaga_compartilhamento_orfao(client, banco, trio):
    (ana, ida), (bia, idb), _ = trio
    client.delete(f"/api/circulo/{ida}", headers=bia)
    with banco() as db:  # simula a corrida: A->B sobrou depois que B saiu
        db.add(CompartilhamentoPosicao(usuario_id=ida, membro_id=idb))
        db.commit()
    vincular(client, ana, bia)
    with banco() as db:
        assert db.query(CompartilhamentoPosicao).count() == 0
    assert client.get("/api/localizacao/membros", headers=bia).json() == []


def test_desligar_apaga_compartilhamento_e_posicao(client, banco, trio):
    (ana, ida), (bia, idb), _ = trio
    compartilhar(client, ana, [idb])
    client.put("/api/localizacao/posicao", json=POS, headers=ana)
    assert compartilhar(client, ana, []).json() == {"membro_ids": []}
    assert client.get("/api/localizacao/membros", headers=bia).json() == []
    with banco() as db:
        assert db.get(PosicaoAoVivo, ida) is None
    assert client.put("/api/localizacao/posicao", json=POS, headers=ana).status_code == 409


def test_posicao_atualiza_em_vez_de_acumular(client, banco, trio):
    (ana, ida), (bia, idb), _ = trio
    compartilhar(client, ana, [idb])
    client.put("/api/localizacao/posicao", json=POS, headers=ana)
    client.put("/api/localizacao/posicao", json={"lat": 10, "lng": 20}, headers=ana)
    assert client.get("/api/localizacao/membros", headers=bia).json()[0]["lat"] == 10
    with banco() as db:
        assert db.query(PosicaoAoVivo).count() == 1


@pytest.mark.parametrize("corpo", [
    {"lat": 91, "lng": 0}, {"lat": -91, "lng": 0}, {"lat": 0, "lng": 181}, {"lat": 0, "lng": -181}, {"lat": 0},
])
def test_posicao_validacao_422(client, trio, corpo):
    (ana, _), (_, idb), _ = trio
    compartilhar(client, ana, [idb])
    assert client.put("/api/localizacao/posicao", json=corpo, headers=ana).status_code == 422


def test_posicao_limite_de_taxa(client, trio):
    (ana, _), (_, idb), _ = trio
    compartilhar(client, ana, [idb])
    codigos = [client.put("/api/localizacao/posicao", json=POS, headers=ana).status_code for _ in range(21)]
    assert codigos[:20] == [204] * 20 and codigos[20] == 429
