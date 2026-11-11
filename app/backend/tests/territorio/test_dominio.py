import pytest

from zonari_api.territorio import dominio


def test_score_soma_0_08_por_confirmado_e_limita_a_1():
    assert dominio.score(0.8349, 1) == 0.9149
    assert dominio.score(0.2, 0) == 0.2
    assert dominio.score(0.95, 5) == 1.0


def test_nivel_cortes_0_5_e_0_9():
    assert dominio.nivel(0.49) == "baixo"
    assert dominio.nivel(0.5) == "moderado"
    assert dominio.nivel(0.89) == "moderado"
    assert dominio.nivel(0.9) == "elevado"


def test_validar_h3_normaliza_e_recusa_malformado():
    assert dominio.validar_h3("  89A81000317FFFF ") == "89a81000317ffff"
    with pytest.raises(ValueError):
        dominio.validar_h3("89a8100031")


def test_linha_semente_ignora_nivel_atencao_do_csv():
    linha = {
        "h3": "89a81000317ffff",
        "score": "0.8349",
        "nivel_atencao": "baixo",
        "bos_12m": "1",
        "bos_furto": "2",
        "bos_roubo": "0",
        "bos_contra_pessoa": "0",
        "bos_outros": "0",
        "total_relatos": "0",
        "bairro": "",
    }
    dados = dominio.linha_semente(linha)
    assert "nivel_atencao" not in dados
    assert dados["score_base"] == 0.8349
    assert dados["bairro"] is None


def test_estimar_base_exige_3_vizinhos_e_tira_media():
    assert dominio.estimar_base([0.5, 0.7]) is None
    assert dominio.estimar_base([0.3, 0.6, 0.9]) == pytest.approx(0.6)
