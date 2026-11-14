from datetime import datetime, timedelta

import pytest

from zonari_api.circulo import dominio as d


def test_codigo_tem_6_caracteres_sem_ambiguos():
    assert not set("01OIL") & set(d.ALFABETO)
    for _ in range(200):
        codigo = d.gerar_codigo()
        assert len(codigo) == 6
        assert set(codigo) <= set(d.ALFABETO)


def test_codigos_gerados_sao_distintos_na_amostra():
    # paradoxo do aniversário: ~0,06% de chance de 1 colisão em 1000 sorteios (31^6 códigos); tolera 1
    assert len({d.gerar_codigo() for _ in range(1000)}) >= 999


def test_normalizar_codigo_tira_espaco_e_maiuscula():
    assert d.normalizar_codigo("  ab2cd3 ") == "AB2CD3"


def test_validade_de_48_horas():
    criado = datetime(2026, 11, 11, 12)
    assert d.expira_em(criado) == criado + timedelta(hours=48)


def test_convite_valido_ate_o_instante_de_expirar():
    expira = datetime(2026, 11, 13, 12)
    assert d.convite_valido(expira, expira - timedelta(seconds=1))
    assert not d.convite_valido(expira, expira)


def test_nao_entra_no_proprio_circulo():
    with pytest.raises(d.ConviteProprio):
        d.validar_entrada(1, 1, False)


def test_nao_duplica_membro():
    with pytest.raises(d.JaMembro):
        d.validar_entrada(1, 2, True)


def test_entrada_valida_passa():
    d.validar_entrada(1, 2, False)
