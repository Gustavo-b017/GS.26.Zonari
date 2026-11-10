"""Camada LLM: retry, fallback de modelo, erros de auth/timeout, extracao de JSON, reparo."""
import pytest
import requests
from pydantic import BaseModel

from tests.conftest import Resp, ok
from zonari_ia.llm import LLMAuthErro, LLMErro, Meta, SaidaInvalida, chamar, extrair_json, gerar_json


class Dec(BaseModel):
    acao: str


def test_sucesso_registra_meta(cfg, http):
    http(ok({"acao": "x"}))
    m = Meta()
    assert chamar([{"role": "user", "content": "oi"}], cfg, m)
    assert (m.modelo, m.tentativas, m.tokens) == ("m1", 1, 42)


def test_429_faz_retry_e_depois_sucesso(cfg, http):
    chamadas = http(Resp(429, {}), ok({"acao": "x"}))
    m = Meta()
    chamar([], cfg, m)
    assert len(chamadas) == 2 and m.modelo == "m1" and "m1:429" in m.falhas


def test_429_persistente_cai_para_proximo_modelo(cfg, http):
    chamadas = http(*[Resp(429, {})] * 4, ok({"acao": "x"}))  # 1 + 3 retries no m1
    m = Meta()
    chamar([], cfg, m)
    assert m.modelo == "m2" and chamadas[-1]["model"] == "m2" and len(chamadas) == 5


def test_401_erro_claro_sem_retry(cfg, http):
    chamadas = http(Resp(401, {}))
    with pytest.raises(LLMAuthErro, match="OPENROUTER_API_KEY"):
        chamar([], cfg, Meta())
    assert len(chamadas) == 1


def test_sem_chave_nao_chama_a_rede(cfg, http):
    chamadas = http()
    with pytest.raises(LLMAuthErro):
        chamar([], type(cfg)(chave="", modelos=cfg.modelos), Meta())
    assert chamadas == []


def test_timeout_em_todos_os_modelos_levanta_llmerro(cfg, http):
    http(*[requests.Timeout()] * 8)
    with pytest.raises(LLMErro, match="Timeout"):
        chamar([], cfg, Meta())


def test_resposta_vazia_e_sem_choices_sao_falha_controlada(cfg, http):
    http(Resp(200, {"choices": []}), Resp(200, {}, ), ok("   "), ok({"acao": "x"}))
    m = Meta()
    chamar([], cfg, m)
    assert m.modelo == "m1" and m.tentativas == 4


def test_response_format_recusado_repete_sem(cfg, http):
    chamadas = http(Resp(400, {}), ok({"acao": "x"}))
    chamar([], type(cfg)(chave="k", modelos=("m1",), json_mode=True, backoff=(0,)), Meta())
    assert "response_format" in chamadas[0] and "response_format" not in chamadas[1]


def test_extrair_json_com_cercas_e_texto():
    assert extrair_json('```json\n{"a": 1}\n```') == '{"a": 1}'
    assert extrair_json('Claro! {"a": 1} espero ajudar') == '{"a": 1}'


def test_json_com_cercas_validado(cfg, http):
    http(ok('```json\n{"acao": "x"}\n```'))
    assert gerar_json([], Dec, cfg, Meta()).acao == "x"


def test_json_invalido_reparo_ok(cfg, http):
    chamadas = http(ok("isto nao e json"), ok({"acao": "x"}))
    m = Meta()
    assert gerar_json([], Dec, cfg, m).acao == "x"
    assert m.reparos == 1 and "rejeitada" in chamadas[1]["messages"][-1]["content"]


def test_reparo_falha_levanta_saida_invalida(cfg, http):
    http(ok("lixo"), ok("lixo de novo"))
    with pytest.raises(SaidaInvalida):
        gerar_json([], Dec, cfg, Meta())


def test_extrair_json_remove_raciocinio():
    assert extrair_json('<think>vou usar {a}</think>{"x":1}') == '{"x":1}'
    assert extrair_json('<THINKING>\nhm {b}\n</thinking>\n```json\n{"x":2}\n```') == '{"x":2}'


def test_payload_pede_reasoning_excluido_e_2000_tokens(cfg, http):
    from zonari_ia.config import carregar
    chamadas = http(ok({"acao": "x"}))
    chamar([], cfg, Meta())
    assert chamadas[0]["reasoning"] == {"exclude": True}
    assert carregar().max_tokens == 2000


def test_excecao_generica_de_requests_e_transitoria(cfg, http):
    chamadas = http(requests.exceptions.ChunkedEncodingError(), ok({"acao": "x"}))
    m = Meta()
    chamar([], cfg, m)
    assert len(chamadas) == 2 and "m1:ChunkedEncodingError" in m.falhas


def test_response_format_recusado_e_lembrado_na_execucao(cfg, http):
    c = type(cfg)(chave="k", modelos=("m1",), json_mode=True, backoff=(0,))
    chamadas = http(Resp(400, {}), ok({"acao": "x"}), ok({"acao": "y"}))
    chamar([], c, Meta())
    chamar([], c, Meta())  # 2a operacao: nao reenvia response_format para m1
    assert "response_format" not in chamadas[2]


def test_http_200_com_erro_de_auth_no_corpo_nao_faz_retry(cfg, http):
    chamadas = http(Resp(200, {"error": {"code": 401, "message": "No auth"}}))
    with pytest.raises(LLMAuthErro):
        chamar([], cfg, Meta())
    assert len(chamadas) == 1
