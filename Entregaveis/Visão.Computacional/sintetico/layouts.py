"""Três layouts de fatura sintética (Enel/energia, Sabesp/água, Claro/telecom). Sem logotipo real:
só o nome da empresa em texto sobre faixa colorida. Cada fatura tem >= 2 endereços (titular + outros)."""
import random

from geo.logradouros import LOGRADOUROS
from sintetico.comum import (LARGURA, ALTURA, codigo_barras, linhas, nova_folha,
                             rodape_ficticio, tabela, texto)


def _end_linhas(logr, num, comp, bairro, cidade, uf, cep):
    l1 = f"{logr}, {num}" + (f" - {comp}" if comp else "")
    return [l1, bairro, f"CEP {cep} - {cidade} - {uf}"]


def _outro_endereco(rng, excluir_logr):
    logr, bairro, cep, *_ = rng.choice([x for x in LOGRADOUROS if x[0] != excluir_logr])
    return _end_linhas(logr, rng.randint(20, 900), "", bairro, "São Paulo", "SP", cep)


def enel(t, n, rng: random.Random):
    img, d = nova_folha()
    d.rectangle([0, 0, LARGURA, 150], fill=(200, 30, 90))
    texto(d, (60, 40), "ENEL", 70, True, (255, 255, 255))
    texto(d, (330, 52), "Distribuição São Paulo", 40, False, (255, 255, 255))
    texto(d, (60, 175), "Nota Fiscal / Conta de Energia Elétrica", 34, True)
    texto(d, (60, 225), "DADOS DO CLIENTE", 26, True, (200, 30, 90))
    y = linhas(d, 60, 265, [t["nome"], f"CPF: {t['cpf']}"])
    texto(d, (60, y + 10), "ENDEREÇO DA INSTALAÇÃO", 24, True, (90, 90, 90))
    y = linhas(d, 60, y + 48, _end_linhas(t["logradouro"], t["numero"], t["complemento"],
                                          t["bairro"], t["cidade"], t["uf"], t["cep"]))
    d.rectangle([700, 225, 1180, 480], outline=(120, 120, 120), width=2)
    linhas(d, 720, 240, [f"Unidade Consumidora: {n['conta']}", f"Referência: {n['mes']}",
                         f"Vencimento: {n['vencimento']}", f"TOTAL A PAGAR: R$ {n['valor']}"], 24, 52)
    y = tabela(d, 60, 560, [("Descrição", 520), ("Consumo", 200), ("Tarifa", 200), ("Valor R$", 200)],
               [["Consumo em kWh", f"{n['consumo']} kWh", "0,89", n["valor"]],
                ["Contribuição iluminação", "-", "-", "12,50"],
                ["Bandeira tarifária", "amarela", "-", "3,10"]])
    texto(d, (60, y + 40), "POSTO DE ATENDIMENTO", 24, True, (90, 90, 90))
    linhas(d, 60, y + 80, _outro_endereco(rng, t["logradouro"]), 24, 34)
    codigo_barras(d, 60, y + 230, 1000, 90, rng)
    texto(d, (60, y + 335), n["barras"], 22)
    texto(d, (60, ALTURA - 190), "Enel Distribuição São Paulo S.A. - CNPJ 00.000.000/0001-00", 22)
    texto(d, (60, ALTURA - 155), "Sede: Av. Dr. Cardoso de Melo, 1450 - Vila Olímpia - CEP 04548-005 - São Paulo - SP", 22)
    rodape_ficticio(d)
    return img


def sabesp(t, n, rng: random.Random):
    img, d = nova_folha((250, 252, 255))
    d.rectangle([0, 0, 380, 190], fill=(0, 90, 160))
    texto(d, (40, 50), "SABESP", 64, True, (255, 255, 255))
    texto(d, (420, 40), "CONTA DE ÁGUA E ESGOTO", 40, True, (0, 90, 160))
    texto(d, (420, 100), f"Fornecimento de água tratada - {n['mes']}", 26)
    d.rectangle([40, 230, 1200, 560], outline=(0, 90, 160), width=3)
    texto(d, (60, 245), "LOCAL DE CONSUMO", 28, True, (0, 90, 160))
    l1, l2, l3 = _end_linhas(t["logradouro"], t["numero"], t["complemento"],
                             t["bairro"], t["cidade"], t["uf"], t["cep"])
    linhas(d, 60, 295, [f"Cliente: {t['nome']}", f"Endereço do imóvel: {l1}", f"{l2} - {l3}",
                        f"RGI (matrícula): {n['conta']}"], 26, 42)
    texto(d, (60, 590), "Dados do hidrômetro e consumo", 28, True)
    y = tabela(d, 40, 640, [("Leitura anterior", 280), ("Leitura atual", 280), ("Consumo", 280), ("Total R$", 320)],
               [[str(n["consumo"]), str(n["consumo"] + 14), "14 m3", n["valor"]]])
    linhas(d, 40, y + 30, [f"Vencimento: {n['vencimento']}", f"Valor a pagar: R$ {n['valor']}"], 28, 44, True)
    d.rectangle([40, y + 160, 1200, y + 340], fill=(235, 240, 248))
    texto(d, (60, y + 175), "AGÊNCIA DE ATENDIMENTO MAIS PRÓXIMA", 24, True)
    linhas(d, 60, y + 215, _outro_endereco(rng, t["logradouro"]), 24, 34)
    codigo_barras(d, 40, y + 380, 1100, 90, rng)
    texto(d, (40, y + 485), n["barras"], 22)
    texto(d, (40, ALTURA - 190), "Cia. de Saneamento Básico do Estado de São Paulo - CNPJ 00.000.000/0001-00", 22)
    texto(d, (40, ALTURA - 155), "Sede: Rua Costa Carvalho, 300 - Pinheiros - CEP 05429-900 - São Paulo - SP", 22)
    rodape_ficticio(d)
    return img


def claro(t, n, rng: random.Random):
    img, d = nova_folha()
    d.rectangle([0, 0, LARGURA, 120], fill=(215, 20, 20))
    texto(d, (60, 25), "CLARO", 66, True, (255, 255, 255))
    texto(d, (420, 45), "Sua fatura digital - Internet, TV e Fone", 34, False, (255, 255, 255))
    d.rectangle([40, 150, 600, 520], outline=(150, 150, 150), width=2)
    texto(d, (60, 165), "Dados de cobrança", 28, True, (215, 20, 20))
    l1 = _end_linhas(t["logradouro"], t["numero"], t["complemento"],
                     t["bairro"], t["cidade"], t["uf"], t["cep"])[0]
    y = linhas(d, 60, 215, [t["nome"], f"CPF {t['cpf']}", "Endereço de cobrança:"], 24, 38)
    linhas(d, 60, y, [f"{l1} - {t['bairro']}", f"{t['cidade']} - {t['uf']} - CEP {t['cep']}"], 24, 38)
    d.rectangle([640, 150, 1200, 520], fill=(250, 235, 235))
    texto(d, (660, 165), "Resumo da fatura", 28, True, (215, 20, 20))
    linhas(d, 660, 215, [f"Contrato: {n['conta']}", f"Mês: {n['mes']}", f"Vencimento: {n['vencimento']}",
                         f"Total: R$ {n['valor']}"], 26, 48)
    y = tabela(d, 40, 570, [("Serviço", 560), ("Período", 300), ("Valor R$", 300)],
               [["Claro Internet Fibra 500MB", n["mes"], n["valor"]], ["Claro TV Básico", n["mes"], "89,90"],
                ["Taxa de adesão (parcela)", n["mes"], "10,00"]])
    texto(d, (40, y + 40), "Central de atendimento e correspondência", 26, True)
    linhas(d, 40, y + 85, ["Central: 10621 (capitais) - SAC 0800 000 0000"] + _outro_endereco(rng, t["logradouro"]), 24, 36)
    codigo_barras(d, 40, y + 260, 1100, 90, rng)
    texto(d, (40, y + 365), n["barras"], 22)
    texto(d, (40, ALTURA - 190), "Claro S.A. - CNPJ 00.000.000/0001-00", 22)
    texto(d, (40, ALTURA - 155), "Sede: Rua Henri Dunant, 780 - Santo Amaro - CEP 04709-110 - São Paulo - SP", 22)
    rodape_ficticio(d)
    return img


LAYOUTS = {"enel": enel, "sabesp": sabesp, "claro": claro}
