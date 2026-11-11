import pytest

from zonari_api.moradia import dominio


@pytest.mark.parametrize("lat,lng", [(-23.5505, -46.6333), (-24.01, -46.83), (-23.35, -46.36)])
def test_dentro_de_sp_aceita_bordas_e_centro(lat, lng):
    assert dominio.dentro_de_sp(lat, lng)


@pytest.mark.parametrize("lat,lng", [(-22.9, -43.2), (-23.5, -46.9), (-24.2, -46.6), (float("nan"), -46.6)])
def test_dentro_de_sp_recusa_fora_da_bbox_e_nan(lat, lng):
    assert not dominio.dentro_de_sp(lat, lng)


def test_validar_coordenada_levanta_fora_de_sp():
    with pytest.raises(dominio.CoordenadaForaDeSP):
        dominio.validar_coordenada(-22.9, -43.2)


def test_validar_origem():
    assert dominio.validar_origem("manual") == "manual"
    with pytest.raises(ValueError):
        dominio.validar_origem("manual", dominio.ORIGENS_OCR)
    with pytest.raises(ValueError):
        dominio.validar_origem("qualquer")


def test_origens_do_confirmar_aceitam_digitado_e_recusam_manual():
    assert dominio.validar_origem("digitado", dominio.ORIGENS_CONFIRMAR) == "digitado"
    assert dominio.validar_origem("ocr_corrigido", dominio.ORIGENS_CONFIRMAR) == "ocr_corrigido"
    with pytest.raises(ValueError):
        dominio.validar_origem("manual", dominio.ORIGENS_CONFIRMAR)


def test_revisao_sem_motivo_nao_reforca():
    endereco = {"logradouro": "R. X", "numero": "1", "bairro": "B", "cidade": "C", "uf": "SP", "cep": "01000-000"}
    reforcada, aviso = dominio.revisao(endereco, 0.9)
    assert reforcada is False
    assert "Revisão reforçada" not in aviso


def test_revisao_reforca_confianca_baixa_ou_campo_vazio():
    reforcada, aviso = dominio.revisao({"logradouro": "R. X", "numero": ""}, 0.5)
    assert reforcada is True
    assert "numero" in aviso and "confiança baixa" in aviso
