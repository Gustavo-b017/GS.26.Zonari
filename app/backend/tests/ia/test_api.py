"""IA no app: LLM sempre mockado (requests.post), nunca rede. Chave só via monkeypatch de env."""
import json
from datetime import timedelta

import h3 as h3_lib
import pytest
import requests

from zonari_api.compartilhado.db import agora
from zonari_api.ia import aplicacao, infra
from zonari_api.territorio.infra import Hexagono

SP = {"lat": -23.5505, "lng": -46.6333}
H3 = h3_lib.latlng_to_cell(SP["lat"], SP["lng"], 9)
SEM_REGISTRO = h3_lib.latlng_to_cell(-23.50, -46.70, 9)
PERGUNTA = "Como cadastro o comprovante de residência da minha casa?"
SEM_TRECHO = "xyzzy qwerty zzzz"


class Resp:
    def __init__(self, status=200, texto=""):
        self.status_code = status
        self._corpo = {"choices": [{"message": {"content": texto}}], "usage": {"total_tokens": 1}}

    def json(self):
        return self._corpo


def aviso_json(**extra):
    base = {"h3_index": H3, "resumo": "Atenção à iluminação fraca em um trecho; movimento normal à noite.", "nivel": "baixo",
            "categorias": ["iluminação"], "recomendacoes": ["Prefira trechos iluminados."], "relatos_considerados": ["p1"],
            "precisa_moderacao": False, "motivo_moderacao": None}
    return json.dumps({**base, **extra}, ensure_ascii=False)


@pytest.fixture(autouse=True)
def isolar(monkeypatch, tmp_path):
    infra._preparar()
    from zonari_ia import config, llm

    monkeypatch.setattr(config, "carregar_env", lambda *a, **k: None)  # nunca ler o .env real do pacote
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr(llm, "ARQUIVO_LOG", tmp_path / "llm.jsonl")
    monkeypatch.setattr("time.sleep", lambda s: None)
    chamadas, fila = [], []

    def post(url, json=None, **kw):
        chamadas.append(json)
        r = fila.pop(0)
        if isinstance(r, Exception):
            raise r
        return r

    monkeypatch.setattr(requests, "post", post)
    llm.SEM_RESPONSE_FORMAT.clear()
    yield fila, chamadas


@pytest.fixture
def llm(isolar):
    return isolar


@pytest.fixture
def com_chave(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "chave-falsa")


@pytest.fixture
def hexagono(banco):
    with banco() as db:
        db.add(Hexagono(h3=H3, score_base=0.5, bos_12m=24, bos_furto=12, bos_roubo=6, bos_outros=6, bairro="CIDADE ADEMAR"))
        db.commit()


def cadastrar(client, email="ana@x.com"):
    r = client.post("/api/auth/registrar", json={"nome": "Ana", "email": email, "senha": "senha-forte-1"})
    return {"Authorization": f"Bearer {r.json()['token']}"}


def relatar(client, cab, **extra):
    r = client.post("/api/pontos", json={"tipo": "luz_apagada", "descricao": "Poste apagado", **SP, **extra}, headers=cab)
    assert r.status_code in (200, 201)


def pegar_aviso(client, cab, h3=H3):
    return client.get(f"/api/ia/avisos/{h3}", headers=cab)


# ---------- aviso ----------

def test_aviso_exige_login(client):
    assert client.get(f"/api/ia/avisos/{H3}").status_code == 401


def test_aviso_sem_chave_503(client, hexagono):
    r = pegar_aviso(client, cadastrar(client))
    assert r.status_code == 503
    assert "indisponível" in r.json()["detail"]


def test_aviso_h3_invalido_e_inexistente(client, com_chave):
    cab = cadastrar(client)
    assert pegar_aviso(client, cab, "xyz").status_code == 422
    assert pegar_aviso(client, cab, "89a81000317fff0").status_code == 404


def test_aviso_sem_dados_nao_chama_modelo(client, com_chave, llm):
    r = pegar_aviso(client, cadastrar(client), SEM_REGISTRO)
    assert r.status_code == 200
    assert r.json() == {"estado": "sem_dados", "aviso": None, "gerado_em": None}
    assert llm[1] == []


def test_aviso_publicado_e_cache_hit(client, com_chave, hexagono, llm):
    fila, chamadas = llm
    cab = cadastrar(client)
    relatar(client, cab)
    fila.append(Resp(texto=aviso_json()))
    a = pegar_aviso(client, cab).json()
    assert a["estado"] == "publicado" and a["aviso"]["nivel"] == "baixo" and a["gerado_em"]
    # prompt usa dados reais: BO mensal (24/12 = 2) e o relato do ponto
    prompt = chamadas[0]["messages"][1]["content"]
    assert "Luz apagada: Poste apagado" in prompt and '"total_30d": 2' in prompt
    b = pegar_aviso(client, cab).json()  # fila vazia: se chamasse o modelo, estouraria
    assert b == a and len(chamadas) == 1


def test_aviso_invalida_com_relato_novo(client, com_chave, hexagono, llm):
    fila, chamadas = llm
    cab = cadastrar(client)
    relatar(client, cab)
    fila += [Resp(texto=aviso_json()), Resp(texto=aviso_json())]
    pegar_aviso(client, cab)
    relatar(client, cab, tipo="rua_deserta", descricao=None)  # tipo diferente: ponto novo no mesmo hexágono
    pegar_aviso(client, cab)
    assert len(chamadas) == 2


def test_aviso_expira_em_24h(client, com_chave, hexagono, llm, monkeypatch):
    fila, chamadas = llm
    cab = cadastrar(client)
    relatar(client, cab)
    fila += [Resp(texto=aviso_json()), Resp(texto=aviso_json())]
    pegar_aviso(client, cab)
    monkeypatch.setattr(aplicacao, "agora", lambda: agora() + timedelta(hours=25))
    pegar_aviso(client, cab)
    assert len(chamadas) == 2


def test_aviso_persiste_no_banco_e_sobrevive_reinicio(client, com_chave, hexagono, llm, banco):
    fila, chamadas = llm
    cab = cadastrar(client)
    relatar(client, cab)
    fila.append(Resp(texto=aviso_json()))
    a = pegar_aviso(client, cab).json()
    with banco() as db:
        linha = db.get(infra.AvisoHexagono, H3)
        assert linha.aviso["nivel"] == "baixo" and linha.assinatura and linha.modelo
    assert infra.AvisoHexagono.__table__.c.h3.primary_key  # uma linha por hexágono
    # "reinício": nada de estado de processo; o único lugar onde o aviso vive é o banco
    assert not hasattr(infra, "_CACHE")
    assert pegar_aviso(client, cab).json() == a and len(chamadas) == 1


def test_aviso_regenerado_sobrescreve_a_linha(client, com_chave, hexagono, llm, banco):
    fila, _ = llm
    cab = cadastrar(client)
    relatar(client, cab)
    fila += [Resp(texto=aviso_json()), Resp(texto=aviso_json(resumo="Resumo novo sobre iluminação e ruas desertas no trecho."))]
    pegar_aviso(client, cab)
    relatar(client, cab, tipo="rua_deserta", descricao=None)
    assert pegar_aviso(client, cab).json()["aviso"]["resumo"].startswith("Resumo novo")
    with banco() as db:
        assert db.query(infra.AvisoHexagono).count() == 1


def test_gravar_duas_vezes_nao_estoura(banco):
    t = agora()
    with banco() as a, banco() as b:
        infra.aviso_gravar(a, H3, t, (1,), {"x": 1}, "m")
        infra.aviso_gravar(b, H3, t, (1, 2), {"x": 2}, "m")  # outra sessão: upsert, sem IntegrityError
        assert infra.aviso_obter(b, H3)[2] == {"x": 2}


def test_aviso_nao_publicavel_vira_indisponivel(client, com_chave, hexagono, llm, banco):
    fila, _ = llm
    cab = cadastrar(client)
    relatar(client, cab)
    fila.append(Resp(texto=aviso_json(precisa_moderacao=True, motivo_moderacao="relato dúbio")))
    r = pegar_aviso(client, cab).json()
    assert r["estado"] == "indisponivel" and r["aviso"] is None
    with banco() as db:
        assert db.get(infra.AvisoHexagono, H3) is None


def test_aviso_fallback_nao_vai_para_cache(client, com_chave, hexagono, llm, banco):
    fila, chamadas = llm
    cab = cadastrar(client)
    relatar(client, cab)
    fila.extend([requests.ConnectionError("fora")] * 40)
    assert pegar_aviso(client, cab).json()["estado"] == "indisponivel"
    n = len(chamadas)
    pegar_aviso(client, cab)
    assert len(chamadas) > n  # tentou de novo
    with banco() as db:
        assert db.get(infra.AvisoHexagono, H3) is None


def test_aviso_chave_recusada_503(client, com_chave, hexagono, llm):
    fila, _ = llm
    cab = cadastrar(client)
    relatar(client, cab)
    fila.append(Resp(status=401))
    assert pegar_aviso(client, cab).status_code == 503


def test_aviso_limite_por_usuario(client):
    cab = cadastrar(client)
    for _ in range(60):
        assert pegar_aviso(client, cab, SEM_REGISTRO).status_code == 200
    assert pegar_aviso(client, cab, SEM_REGISTRO).status_code == 429


# ---------- chat ----------

def chat(client, cab, pergunta=PERGUNTA):
    return client.post("/api/ia/chat", json={"pergunta": pergunta}, headers=cab)


def test_chat_exige_login(client):
    assert client.post("/api/ia/chat", json={"pergunta": PERGUNTA}).status_code == 401


def test_chat_sem_chave_503(client):
    assert chat(client, cadastrar(client)).status_code == 503


def test_chat_responde_com_fontes(client, com_chave, llm):
    from zonari_ia.recuperacao import recuperar

    trecho = recuperar(PERGUNTA, infra._base())[0]
    llm[0].append(Resp(texto=json.dumps({"resposta": "Envie o comprovante no cadastro da casa.", "fontes": [trecho.id],
                                          "confianca": "alta", "fora_do_escopo": False})))
    r = chat(client, cadastrar(client))
    assert r.status_code == 200
    assert r.json()["fontes"] == [trecho.id] and r.json()["resposta"].startswith("Envie")


def test_chat_sem_trecho_relevante_nao_chama_modelo(client, com_chave, llm):
    r = chat(client, cadastrar(client), SEM_TRECHO)
    assert r.status_code == 200 and r.json()["fora_do_escopo"] is True and llm[1] == []


def test_chat_pergunta_vazia_ou_longa_422(client, com_chave):
    cab = cadastrar(client)
    assert chat(client, cab, "   ").status_code == 422
    assert chat(client, cab, "a" * 501).status_code == 422


def test_chat_limite(client, com_chave):
    cab = cadastrar(client)
    for _ in range(20):
        assert chat(client, cab, SEM_TRECHO).status_code == 200
    assert chat(client, cab, SEM_TRECHO).status_code == 429
