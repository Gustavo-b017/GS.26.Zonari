from datetime import datetime, timedelta

import pytest

from zonari_api.atencao import dominio


def test_tipo_lista_fechada():
    assert dominio.validar_tipo("rua_deserta") == "rua_deserta"
    with pytest.raises(ValueError):
        dominio.validar_tipo("buraco")


def test_descricao_opcional_e_limpa():
    assert dominio.validar_descricao(None) is None
    assert dominio.validar_descricao("   ") is None
    assert dominio.validar_descricao("  Poste sem luz  ") == "Poste sem luz"


def test_descricao_ate_140():
    assert dominio.validar_descricao("a" * 140) == "a" * 140
    with pytest.raises(ValueError):
        dominio.validar_descricao("a" * 141)


@pytest.mark.parametrize("texto", ["CPF 123.456.789-09", "ligar 11 91234-5678", "fale: ana@exemplo.com", "carro ABC-1D23"])
def test_descricao_recusa_dado_pessoal(texto):
    with pytest.raises(ValueError):
        dominio.validar_descricao(texto)


@pytest.mark.parametrize("texto", ["ligue 11 98888 7777", "123 456 789 10", "fulano arroba gmail ponto com",
    "fulano arroba gmail dot com", "fulano [at] gmail [dot] com", "fulano (at) gmail", "me chama no zap nove nove oito sete seis cinco quatro três dois um",
    "onze nove oito oito oito sete sete sete sete"])
def test_descricao_recusa_pii_disfarcada(texto):
    with pytest.raises(ValueError):
        dominio.validar_descricao(texto)


@pytest.mark.parametrize("texto", ["poste apagado desde as nove horas", "duas casas sem luz", "um dois três postes apagados", "ponto comercial escuro"])
def test_descricao_falso_positivo_aceita(texto):
    assert dominio.validar_descricao(texto) == texto


def test_descricao_sem_pii_aceita():
    assert dominio.validar_descricao("poste 3 apagado desde 2 semanas") == "poste 3 apagado desde 2 semanas"


def test_local_so_em_sao_paulo():
    dominio.validar_local(-23.5505, -46.6333)
    with pytest.raises(ValueError):
        dominio.validar_local(-22.9068, -43.1729)  # Rio de Janeiro


def test_bbox_ordem_minlng_minlat_maxlng_maxlat():
    assert dominio.interpretar_bbox("-46.8,-23.7,-46.5,-23.4") == (-46.8, -23.7, -46.5, -23.4)


@pytest.mark.parametrize("texto", ["", "1,2,3", "a,b,c,d", "-46.5,-23.4,-46.8,-23.7", "nan,1,2,3"])
def test_bbox_malformada_recusada(texto):
    with pytest.raises(ValueError):
        dominio.interpretar_bbox(texto)


def test_expira_30_dias_apos_criacao():
    assert dominio.expira_em(datetime(2026, 11, 1, 12)) == datetime(2026, 12, 1, 12)


def test_ativo_exclui_oculto_e_expirado():
    agora = datetime(2026, 11, 11)
    assert dominio.esta_ativo(False, agora + timedelta(days=1), agora)
    assert not dominio.esta_ativo(True, agora + timedelta(days=1), agora)
    assert not dominio.esta_ativo(False, agora, agora)


def test_confirmado_exige_uma_confirmacao():
    assert not dominio.confirmado(0)
    assert dominio.confirmado(1)


def test_autor_e_segunda_confirmacao_recusadas():
    assert dominio.motivo_nao_confirmar(1, 1, False) is not None
    assert dominio.motivo_nao_confirmar(1, 2, True) is not None
    assert dominio.motivo_nao_confirmar(1, 2, False) is None


def test_haversine_zero_e_metros_reais():
    assert dominio.distancia_m(-23.55, -46.63, -23.55, -46.63) == 0
    # 0,0004 grau de latitude ~ 44,5 m; 0,0005 ~ 55,6 m
    assert dominio.distancia_m(-23.55, -46.63, -23.5496, -46.63) == pytest.approx(44.5, abs=0.5)
    assert dominio.distancia_m(-23.55, -46.63, -23.5495, -46.63) == pytest.approx(55.6, abs=0.5)


def test_raio_de_agrupamento_50_metros():
    assert dominio.esta_perto(-23.55, -46.63, -23.5496, -46.63)  # 44,5 m
    assert not dominio.esta_perto(-23.55, -46.63, -23.5495, -46.63)  # 55,6 m


@pytest.mark.parametrize("confirmacoes, esperado", [(0, "baixa"), (1, "media"), (2, "media"), (3, "alta"), (9, "alta")])
def test_gravidade_por_confirmacoes(confirmacoes, esperado):
    assert dominio.gravidade(confirmacoes) == esperado


def test_ja_relatou_autor_ou_confirmou():
    assert dominio.ja_relatou(1, 1, False)
    assert dominio.ja_relatou(1, 2, True)
    assert not dominio.ja_relatou(1, 2, False)
