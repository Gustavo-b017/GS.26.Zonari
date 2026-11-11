import pytest

from zonari_api.identidade import dominio


def test_normaliza_email():
    assert dominio.normalizar_email("  Ana@Exemplo.COM ") == "ana@exemplo.com"


def test_email_invalido_levanta():
    with pytest.raises(ValueError):
        dominio.normalizar_email("sem-arroba")


def test_senha_minima_so_no_cadastro():
    with pytest.raises(ValueError):
        dominio.validar_senha("1234567")
    assert dominio.validar_senha("12345678") == "12345678"
    assert dominio.validar_senha("x", novo=False) == "x"


def test_senha_acima_de_72_bytes_recusada():
    with pytest.raises(ValueError):
        dominio.validar_senha("ç" * 37)  # 74 bytes em UTF-8


def test_nome_vazio_recusado():
    with pytest.raises(ValueError):
        dominio.validar_nome("   ")


def test_papel_padrao_e_validado():
    assert dominio.PAPEL_PADRAO == "morador"
    assert dominio.validar_papel("operador") == "operador"
    with pytest.raises(ValueError):
        dominio.validar_papel("admin")
