"""Testes da referência (pytest ou `python test_regras.py`)."""
import regras as R


def _l(**kw):
    base = dict(carimbo_data_hora="2026-07-01 10:00:00", nome="X", telefone="1", cpf="1", bairro="Lapa",
                categoria="furto", latitude="-23.52", longitude="-46.70",
                texto="Furto de bicicleta na esquina da rua.", status="", protocolo="")
    return {**base, **kw}


def _status(**kw):
    return R.triar(_l(**kw), set())


def test_normaliza_acento_caixa_e_espaco():
    assert R.norm_bairro("  Tatuapé ") == "TATUAPE"
    assert R.norm_bairro("consolação") == "CONSOLACAO"
    assert R.norm_bairro("Brás") == "BRAS" and R.norm_bairro("SÃO") == "SAO" and R.norm_bairro(None) == ""
    assert _status(bairro="  república ") == "REGISTRAR"
    assert _status(categoria=" FURTO ") == "REGISTRAR"


def test_caixa_de_sp_inclusiva_e_coordenada_nao_numerica():
    assert _status(latitude="-24.01", longitude="-46.83") == "REGISTRAR"
    assert _status(latitude="-23.35", longitude="-46.36") == "REGISTRAR"
    for lat, lon in [("-22.90", "-43.17"), ("-23.34", "-46.60"), ("-23.55", "-46.84"), ("n/d", "-46.60"),
                     ("-23,55", "-46.60"), ("", "-46.60")]:
        assert _status(latitude=lat, longitude=lon) == "REVISAO: coordenada invalida", (lat, lon)


def test_ordem_das_regras_primeiro_motivo_vence():
    tudo_errado = dict(texto="bandido", bairro="Narnia", categoria="x", latitude="0", longitude="0")
    assert _status(**tudo_errado) == "REVISAO: texto curto"
    tudo_errado["texto"] = "Esse bandido mora na esquina, meu cpf."
    assert _status(**tudo_errado) == "REVISAO: bairro invalido"
    tudo_errado["bairro"] = "Lapa"
    assert _status(**tudo_errado) == "REVISAO: categoria invalida"
    tudo_errado["categoria"] = "furto"
    assert _status(**tudo_errado) == "REVISAO: coordenada invalida"
    tudo_errado.update(latitude="-23.5", longitude="-46.6")
    assert _status(**tudo_errado) == "REVISAO: possivel dado pessoal"      # cpf antes de bandido
    assert _status(**{**tudo_errado, "texto": "Esse bandido mora na esquina da rua."}) == "REVISAO: palavra de alerta"


def test_dado_pessoal_e_alerta():
    for t in ["Me liguem no telefone depois das 18h.", "Chama no Whats que eu explico tudo.",
              "Meu CPF foi usado nesse golpe aqui na rua.", "Liguem onze nove oito sete seis cinco quatro."]:
        assert _status(texto=t) == "REVISAO: possivel dado pessoal", t
    for t in ["Vagabundo vive na esquina da praça.", "Vão matar alguém nessa rua escura.", "Um ladrão levou a bolsa dela."]:
        assert _status(texto=t) == "REVISAO: palavra de alerta", t
    assert _status(texto="Furto de celular perto do ponto de ônibus.") == "REGISTRAR"
    assert _status(texto="x" * 14) == "REVISAO: texto curto" and _status(texto=" " * 20 + "x" * 14) == "REVISAO: texto curto"


def test_duplicado_so_depois_das_outras_regras_e_so_se_aprovado():
    _, ap, c = R.processar([_l(), _l(bairro=" LAPA ", texto="FURTO de bicicleta na esquina da rua."),
                            _l(texto="Furto de moto na avenida principal."), _l(categoria="x")])
    assert [a["relato_id"] for a in ap] == ["ZN-0001", "ZN-0002"]
    assert (c["lidos"], c["aprovados"], c["duplicados"], c["revisao"]) == (4, 2, 1, 1)
    # mesma chave, outro bairro = nao e duplicado
    _, ap, c = R.processar([_l(), _l(bairro="Mooca")])
    assert c["duplicados"] == 0 and len(ap) == 2


def test_reexecucao_idempotente_e_falha_refeita():
    linhas = [_l(), _l(texto="Furto de moto na avenida principal."), _l(texto="Furto de moto na avenida principal.")]
    saida, ap, c = R.processar(linhas, enviar=lambda r: "moto" not in r["texto"])
    assert [l["status"] for l in saida] == ["APROVADO", "FALHA NO ENVIO", "FALHA NO ENVIO"] and c["falhas"] == 2
    saida2, ap2, c2 = R.processar(saida)  # 2a execucao: pula o APROVADO, refaz as falhas (e o 3o vira duplicado do 2o)
    assert [l["status"] for l in saida2] == ["APROVADO", "APROVADO", "DUPLICADO"]
    assert c2["pulados"] == 1 and [a["relato_id"] for a in ap2] == ["ZN-0002"]
    saida3, ap3, c3 = R.processar(saida2)  # 3a: tudo ja processado, nada reenviado
    assert c3["pulados"] == 3 and not ap3


def test_lgpd_saida_so_tem_campos_do_relato():
    _, ap, _ = R.processar([_l(nome="Fulana", telefone="(11) 90000-0001", cpf="123.456.789-00")])
    assert set(ap[0]) == set(R.COLUNAS_SAIDA)
    assert "Fulana" not in str(ap) and "90000" not in str(ap) and "123.456" not in str(ap)


def test_csv_do_portal_cabecalho_e_aspas():
    ap = [dict(relato_id="ZN-0001", bairro="LAPA", latitude="-23.5", longitude="-46.6", categoria="furto",
               data="2026-07-01", texto='Poste "apagado", escuro', confirmacoes=1)]
    assert R.csv_texto(ap) == ("relato_id,bairro,latitude,longitude,categoria,data,texto,confirmacoes\n"
                               'ZN-0001,LAPA,-23.5,-46.6,furto,2026-07-01,"Poste ""apagado"", escuro",1\n')


def test_dataset_de_38_linhas_bate_com_o_esperado():
    import gerar_dados as G
    saida, ap, c = R.processar(G.montar_linhas())
    assert c == dict(lidos=38, aprovados=18, revisao=17, duplicados=3, falhas=0, pulados=0)
    assert [a["relato_id"] for a in ap] == [f"ZN-{i:04d}" for i in range(1, 19)]


if __name__ == "__main__":
    for nome, f in list(globals().items()):
        if nome.startswith("test_"):
            f()
    print("ok")
