"""Testes da referência (pytest ou `python test_regras.py`)."""
import regras as R


def _l(**kw):
    base = dict(data="2026-07-01", bairro="LAPA", categoria="furto", latitude="-23.52", longitude="-46.70",
                texto="Furto de bicicleta na esquina da rua.", status="", protocolo="")
    return {**base, **kw}


def test_cada_regra():
    assert R.triar(_l()) == "REGISTRAR"
    assert R.triar(_l(status="APROVADO")) == "REGISTRAR"  # status antigo e ignorado
    assert R.triar(_l(texto="x" * 14)) == "REVISAO: texto curto"
    assert R.triar(_l(texto=" " * 20 + "x" * 14)) == "REVISAO: texto curto"  # Trim antes de medir
    for t in ["Me liguem no telefone depois das 18h.", "Chama no Whats que eu explico tudo.",
              "Meu CPF foi usado nesse golpe aqui na rua.", "Liguem onze nove oito sete seis cinco quatro."]:
        assert R.triar(_l(texto=t)) == "REVISAO: dado pessoal", t


def test_ordem_primeira_que_bate_vence():
    assert R.triar(_l(texto="meu cpf")) == "REVISAO: texto curto"               # curto antes de dado pessoal
    assert R.triar(_l(texto="Meu CPF foi usado nesse golpe.")) == "REVISAO: dado pessoal"


def test_rodar_2x_da_o_mesmo_resultado():
    import gerar_dados as G
    s1, ap1, c1 = R.processar(G.montar_linhas())
    s2, ap2, c2 = R.processar(s1)  # 2a execucao sobre a planilha ja preenchida
    assert c1 == c2 == dict(lidos=12, aprovados=7, revisao=5)
    assert [l["status"] for l in s1] == [l["status"] for l in s2] and ap1 == ap2


def test_dataset_de_12_linhas_bate_com_o_esperado():
    import gerar_dados as G
    saida, ap, c = R.processar(G.montar_linhas())
    assert c == dict(lidos=12, aprovados=7, revisao=5)
    assert [a["relato_id"] for a in ap] == [f"ZN-{i:04d}" for i in range(1, 8)]
    status = [l["status"] for l in saida]
    assert status.count("REVISAO: texto curto") == 2 and status.count("REVISAO: dado pessoal") == 3


if __name__ == "__main__":
    for nome, f in list(globals().items()):
        if nome.startswith("test_"):
            f()
    print("ok")
