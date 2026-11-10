"""Testes da referência (pytest ou `python test_regras.py`)."""
import regras as R


def test_mascara_cpf_e_telefone():
    t = R.mascarar("CPF 123.456.789-00 e 12345678900, ligue (11) 90000-0001 ou 11 90000-0002")
    assert t == "CPF ***.***.***-** e ***.***.***-**, ligue (**) *****-**** ou (**) *****-****"
    assert R.mascarar("  a   b \n c ") == "a b c"
    assert R.mascarar(None) == ""


def test_normalizacao():
    assert R.normalizar_bairro("  Tatuapé ") == "TATUAPE"
    assert R.normalizar_bairro("consolação") == "CONSOLACAO"
    assert R.normalizar_bairro("vila   mariana") == "VILA MARIANA"
    assert R.normalizar_texto("Poste apagado, na RUA!") == "poste apagado na rua"


def test_caixa_de_sp():
    assert R.dentro_de_sp(-23.55, -46.63)
    assert not R.dentro_de_sp(-22.90, -43.17)   # Rio
    assert not R.dentro_de_sp(-23.55, -47.06)   # Campinas
    assert R.dentro_de_sp(-24.01, -46.83) and R.dentro_de_sp(-23.35, -46.36)  # bordas inclusas


def _linha(**kw):
    base = dict(carimbo_data_hora="2026-07-01 10:00:00", nome="X", telefone="1", cpf="1", bairro="Lapa",
                categoria="furto", latitude="-23.52", longitude="-46.70", texto="Furto de bicicleta na esquina da rua.")
    return {**base, **kw}


def test_dedupe_vira_confirmacoes_e_ids_sequenciais():
    ap, rev, n = R.processar([_linha(), _linha(bairro=" LAPA", texto="FURTO de bicicleta na esquina da rua"),
                              _linha(texto="Outro furto de moto na avenida principal."), _linha(categoria="x")])
    assert n == 4 and len(rev) == 1 and rev[0]["motivo"] == "categoria invalida"
    assert [a["relato_id"] for a in ap] == ["rpa-0001", "rpa-0002"]
    assert [a["confirmacoes"] for a in ap] == [2, 1]
    assert ap[0]["data"] == "2026-07-01"


def test_motivos_e_erro_de_processamento():
    ap, rev, _ = R.processar([_linha(texto="curto"), _linha(bairro="Narnia"), _linha(latitude="0", longitude="0"),
                              _linha(texto="Aquele bandido mora na esquina da rua."), _linha(carimbo_data_hora="ontem")])
    assert not ap
    assert [r["motivo"] for r in rev] == ["texto vazio ou curto", "bairro invalido", "coordenada fora de sao paulo",
                                          "palavra de alerta", "erro de processamento"]
    assert all("nome" not in r and "cpf" not in r for r in rev)


def test_dados_pessoais_nao_vazam_na_saida():
    ap, _, _ = R.processar([_linha(texto="Meu CPF 123.456.789-00 e tel (11) 90000-0009 furtado na rua")])
    assert "123.456" not in ap[0]["texto"] and "90000" not in ap[0]["texto"]


if __name__ == "__main__":
    for nome, f in list(globals().items()):
        if nome.startswith("test_"):
            f()
    print("ok")
