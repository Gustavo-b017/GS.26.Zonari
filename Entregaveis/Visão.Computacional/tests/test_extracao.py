from geo.geocodificar import buscar_tabela, geocodificar, h3_index
from pipeline.classificar import classificar
from pipeline.extrair import candidatos, confianca, parse_endereco
from pipeline.validar import normalizar_cep, validar


def L(texto, x, y, conf=95):
    return {"texto": texto, "conf": conf, "bbox": (x, y, 500, 28)}


def test_parse_layouts():
    a = parse_endereco("Avenida Lins de Vasconcelos, 2937 - Casa 2 | Cambuci | CEP 01538-001 - São Paulo - SP")
    assert (a["logradouro"], a["numero"], a["complemento"], a["bairro"], a["cidade"], a["uf"], a["cep"]) == \
        ("Avenida Lins de Vasconcelos", "2937", "Casa 2", "Cambuci", "São Paulo", "SP", "01538-001")
    b = parse_endereco("Rua Cotoxó, 953 - Conj 71 - Pompeia | São Paulo - SP - CEP 05021-000")
    assert (b["complemento"], b["bairro"], b["cidade"], b["cep"]) == ("Conj 71", "Pompeia", "São Paulo", "05021-000")
    c = parse_endereco("Rua Frei Caneca, 2465 | Consolação - CEP 01307-001 - São Paulo - SP")
    assert c["bairro"] == "Consolação" and c["cidade"] == "São Paulo" and c["complemento"] == ""


def test_titular_vence_sede_e_agencia():
    linhas = [L("ENDEREÇO DA INSTALAÇÃO", 60, 100), L("Rua Oscar Freire, 123", 60, 140),
              L("Jardim Paulista", 60, 178), L("CEP 01426-001 - São Paulo - SP", 60, 216),
              L("POSTO DE ATENDIMENTO", 60, 500), L("Avenida Casper Líbero, 441", 60, 540),
              L("Santa Ifigênia", 60, 578), L("CEP 01033-000 - São Paulo - SP", 60, 616),
              L("Sede: Av. Dr. Cardoso de Melo, 1450 - Vila Olímpia - CEP 04548-005 - São Paulo - SP", 60, 1600)]
    c = candidatos(linhas, "enel")
    assert c[0]["campos"]["logradouro"] == "Rua Oscar Freire" and c[0]["campos"]["cep"] == "01426-001"
    assert c[0]["score"] > c[1]["score"] and len(c) == 3
    assert confianca(c) > 0.5


def test_classificar():
    assert classificar("ENEL Distribuição São Paulo\nUnidade Consumidora 123 kWh")["empresa"] == "enel"
    assert classificar("CONTA DE ÁGUA E ESGOTO sabesp hidrômetro")["empresa"] == "sabesp"
    assert classificar("Eleel? CLARO fatura digital internet")["empresa"] == "claro"
    assert classificar("Supermercado Bom Preço total 31,80")["empresa"] == "desconhecida"
    assert classificar("Enei Distribuição kWh")["empresa"] == "enel"  # OCR leu Enei: tolerância a 1 letra


def test_validar():
    ok = dict(logradouro="Rua A", numero="10", cidade="São Paulo", uf="SP", cep="01310-100")
    assert validar(ok) == []
    assert any("CEP" in e for e in validar({**ok, "cep": "123"}))
    assert any("UF" in e for e in validar({**ok, "uf": "XX"}))
    assert any("obrigatório" in e for e in validar({**ok, "logradouro": ""}))
    assert normalizar_cep("01310100") == "01310-100" and normalizar_cep("abc") == ""


def test_geocodificar_e_h3():
    g = geocodificar({"logradouro": "Av. Paulista", "cep": "01310-100"})
    assert g["fonte"] == "tabela_local" and g["nivel"] == "cep+logradouro"
    assert len(h3_index(g["lat"], g["lng"])) == 15
    assert buscar_tabela("Avenida Paulist", "")[1] == "logradouro"  # erro de 1 letra do OCR
    assert geocodificar({"logradouro": "Rua Inexistente Zzz", "cep": "99999-999", "cidade": "X", "uf": "SP"}) is None
