"""Aviso do hexagono: anonimizacao, regras de negocio, reparo, fallback, moderacao."""
import json

import pytest

from tests.conftest import Resp, aviso_valido, carregar_hex, ok
from zonari_ia.anonimizar import anonimizar, contem_dado_pessoal
from zonari_ia.aviso import gerar_aviso
from zonari_ia.llm import RegraViolada
from zonari_ia.regras import validar_aviso
from zonari_ia.schemas import AvisoHexagono


# --- anonimizacao ---
@pytest.mark.parametrize("texto,marca", [
    ("placa ABC-1234 parada", "[PLACA]"), ("carro BRA2E19 fugiu", "[PLACA]"),
    ("CPF 123.456.789-09 do homem", "[CPF]"), ("ligue (11) 91234-5678 agora", "[TELEFONE]"),
    ("escreva para joao.pereira@exemplo.com", "[EMAIL]"),
    ("o Sr. Carlos Almeida mexeu", "[PESSOA]"), ("meu vizinho João Pereira grita", "[PESSOA]"),
    ("Dona Maria viu tudo", "[PESSOA]"), ("na Rua das Flores, 123 houve furto", "[Nº]"),
])
def test_anonimiza(texto, marca):
    saida, contagem = anonimizar(texto)
    assert marca in saida and contagem


def test_anonimizacao_remove_valores_originais():
    h = carregar_hex(3)
    saida, _ = anonimizar(" ".join(r.texto for r in h.relatos))
    for vazado in ["Carlos", "Almeida", "ABC-1234", "123.456.789-09", "91234-5678", "joao.pereira", "BRA2E19", "João Pereira"]:
        assert vazado not in saida


def test_texto_sem_dado_pessoal_nao_muda():
    t = "Poste apagado na esquina da padaria."
    assert anonimizar(t) == (t, {})


def test_prompt_enviado_ao_modelo_vai_anonimizado(cfg, http):
    h = carregar_hex(3)
    chamadas = http(ok(aviso_valido(h, nivel="elevado")))
    gerar_aviso(h, cfg)
    enviado = json.dumps(chamadas[0]["messages"], ensure_ascii=False)
    assert "ABC-1234" not in enviado and "Carlos" not in enviado and "[PLACA]" in enviado


# --- regras ---
def test_vocabulario_alarmista_rejeitado():
    h = carregar_hex(2)
    a = AvisoHexagono(**aviso_valido(h, nivel="moderado", resumo="Este bairro é perigoso, evite o bairro à noite."))
    with pytest.raises(RegraViolada, match="alarmista"):
        validar_aviso(a, h)


def test_id_de_relato_inexistente_rejeitado():
    h = carregar_hex(1)
    with pytest.raises(RegraViolada, match="r99"):
        validar_aviso(AvisoHexagono(**aviso_valido(h, relatos_considerados=["r99"])), h)


def test_nivel_elevado_sem_volume_rejeitado():
    h = carregar_hex(1)  # volume 3
    with pytest.raises(RegraViolada, match="elevado"):
        validar_aviso(AvisoHexagono(**aviso_valido(h, nivel="elevado")), h)


def test_dado_pessoal_no_resumo_rejeitado():
    h = carregar_hex(1)
    a = AvisoHexagono(**aviso_valido(h, resumo="Atenção: ligue para (11) 91234-5678 se vir algo estranho."))
    assert contem_dado_pessoal(a.resumo)
    with pytest.raises(RegraViolada, match="dado pessoal"):
        validar_aviso(a, h)


def test_resumo_acima_de_280_nao_passa_no_schema():
    with pytest.raises(Exception):
        AvisoHexagono(**aviso_valido(carregar_hex(1), resumo="a" * 281))


# --- pipeline ---
def test_aviso_limpo_e_publicavel(cfg, http):
    h = carregar_hex(1)
    http(ok(aviso_valido(h)))
    r = gerar_aviso(h, cfg)
    assert r.origem == "modelo" and r.publicavel and not r.aviso.precisa_moderacao


def test_violacao_de_regra_reparo_ok(cfg, http):
    h = carregar_hex(1)
    chamadas = http(ok(aviso_valido(h, resumo="Bairro perigoso, evite o bairro.")), ok(aviso_valido(h)))
    r = gerar_aviso(h, cfg)
    assert r.origem == "modelo" and r.meta.reparos == 1
    assert "alarmista" in chamadas[1]["messages"][-1]["content"]


def test_reparo_falha_usa_fallback_deterministico_nao_publicavel(cfg, http):
    h = carregar_hex(2)
    http(ok("lixo"), ok("lixo"))
    r = gerar_aviso(h, cfg)
    assert r.origem == "fallback" and not r.publicavel and r.aviso.precisa_moderacao
    assert r.aviso.nivel == "moderado" and "golpe digital" in r.aviso.categorias and r.aviso.relatos_considerados == []


def test_todos_modelos_fora_do_ar_tambem_cai_no_fallback(cfg, http):
    http(*[Resp(500, {})] * 8)
    r = gerar_aviso(carregar_hex(1), cfg)
    assert r.origem == "fallback" and not r.publicavel


def test_relatos_com_dado_pessoal_e_alarmismo_forcam_moderacao(cfg, http):
    h = carregar_hex(3)
    http(ok(aviso_valido(h, nivel="elevado")))
    r = gerar_aviso(h, cfg)
    assert r.origem == "modelo" and not r.publicavel
    m = r.aviso.motivo_moderacao
    assert "dado pessoal" in m and "alarmista" in m and "instruir" in m
    assert {"cpf", "placa", "telefone", "email", "nome"} <= set(r.anonimizacao)


# --- corte deterministico do resumo (ultimo recurso apos o reparo) ---
def test_resumo_longo_corta_na_ultima_frase_completa(cfg, http):
    h = carregar_hex(1)
    longo = "Atenção à iluminação fraca perto da padaria. " + "Movimento normal à noite, sem mais ocorrências registradas " * 6
    http(ok(aviso_valido(h, resumo=longo)), ok(aviso_valido(h, resumo=longo)))
    r = gerar_aviso(h, cfg)
    assert r.origem == "modelo" and r.aviso.resumo == "Atenção à iluminação fraca perto da padaria."
    assert "corte_deterministico_aplicado" in r.meta.falhas


def test_resumo_longo_sem_frase_corta_na_palavra_com_reticencias(cfg, http):
    h = carregar_hex(1)
    longo = "Atenção à iluminação fraca perto da padaria " * 10
    http(ok(aviso_valido(h, resumo=longo)), ok(aviso_valido(h, resumo=longo)))
    r = gerar_aviso(h, cfg)
    assert r.origem == "modelo" and r.aviso.resumo.endswith("…") and len(r.aviso.resumo) <= 280


def test_corte_nao_fura_vocabulario_alarmista(cfg, http):
    h = carregar_hex(1)
    longo = "Zona de risco aqui. " + "x" * 300
    http(ok(aviso_valido(h, resumo=longo)), ok(aviso_valido(h, resumo=longo)))
    assert gerar_aviso(h, cfg).origem == "fallback"


def test_gerar_so_avisos_grava_arquivo_separado(cfg, http, monkeypatch, tmp_path):
    from evidencias import gerar
    monkeypatch.setattr(gerar.config, "carregar", lambda: cfg)
    monkeypatch.setattr(gerar, "SAIDA", tmp_path)
    monkeypatch.setenv("ZONARI_THROTTLE_S", "0")
    chamadas = http(*[ok(aviso_valido(carregar_hex(n))) for n in (1, 2, 3, 4)])
    assert gerar.main(["--so-avisos"]) == 0 and len(chamadas) == 4
    arqs = [a.name for a in tmp_path.glob("execucao_*")]
    assert len(arqs) == 1 and arqs[0].endswith("_avisos.md") and "Bot de ajuda" not in (tmp_path / arqs[0]).read_text(encoding="utf-8")
