"""Gera (seed fixa) Data/Input/relatos_recebidos.xlsx limpo e o esperado em referencia/esperado/.

Uso: python referencia/gerar_dados.py   (precisa de openpyxl)
Rode de novo para RESETAR a entrada depois de executar o robô (o robô escreve status/protocolo no próprio xlsx).
Dados 100% FICTÍCIOS: nomes inventados, CPFs inválidos, telefones (11) 90000-00NN.
"""
import csv
import random
from pathlib import Path

import openpyxl

import regras as R

ROBO = Path(__file__).resolve().parent.parent
SEED = 26

CENTRO = {  # centro aproximado do bairro (lat, lon)
    "SANTANA": (-23.5013, -46.6256), "BELA VISTA": (-23.5614, -46.6479), "TATUAPE": (-23.5405, -46.5760),
    "BARRA FUNDA": (-23.5267, -46.6649), "LIBERDADE": (-23.5586, -46.6350), "PINHEIROS": (-23.5670, -46.6914),
    "MOOCA": (-23.5605, -46.5990), "LAPA": (-23.5236, -46.7026), "VILA MARIANA": (-23.5894, -46.6358),
    "BRAS": (-23.5448, -46.6190), "REPUBLICA": (-23.5430, -46.6425), "SE": (-23.5502, -46.6333),
    "JARDIM PAULISTA": (-23.5700, -46.6520), "CONSOLACAO": (-23.5560, -46.6600), "BOM RETIRE": (-23.5280, -46.6370),
    "ITAIM BIBI": (-23.5850, -46.6770), "IPIRANGA": (-23.5900, -46.6060), "SANTO AMARO": (-23.6540, -46.7050),
}
NOMES = ["Ana Prado", "Bruno Meireles", "Carla Nogueira", "Diego Albuquerque", "Elaine Torres", "Fabio Camargo",
         "Gisele Andrade", "Hugo Valente", "Iara Fontes", "Jonas Peixoto", "Karen Sampaio", "Leandro Dias"]

# (bairro como digitado, categoria como digitada, texto): relatos válidos e únicos
VALIDOS = [
    ("Santana", "furto", "Furtos de celular perto do ponto de ônibus, vale atenção no fim da tarde."),
    ("BELA VISTA", "iluminação", "Iluminação fraca na travessa ao lado da praça, pedestres pedem manutenção."),
    ("Tatuapé", "perturbação", "Som alto na rua até de madrugada nos fins de semana, vizinhos incomodados."),
    ("barra funda", "roubo", "Roubo de bicicleta em frente ao terminal, aconteceu duas vezes esta semana."),
    ("Liberdade", "golpe digital", "Golpe de falsa central de cartão circulando entre comerciantes da região."),
    ("Pinheiros", "outro", "Lixo acumulado na esquina há vários dias, a coleta não passou."),
    ("Mooca", "furto", "Furto de fios de cobre na obra abandonada da esquina, local fica deserto à noite."),
    ("República", "roubo", "Roubo de bolsa na saída do metrô, movimento intenso e pouca vigilância."),
    ("Consolação", "iluminação", "Poste apagado há alguns dias na esquina, a calçada fica escura à noite."),
    ("Sé", "furto", "Furtos de carteira na escadaria da praça em horários de pico."),
    ("Lapa", "perturbação", "Obra com barulho fora do horário permitido, moradores relatam incômodo."),
    ("Bom Retiro", "outro", "Calçada quebrada em frente à escola, risco de queda para crianças e idosos."),
    ("Vila Mariana", "golpe digital", "Falso aviso de entrega por mensagem pedindo pagamento de taxa, atenção."),
    ("Ipiranga", "roubo", "Roubo de celular na ciclovia no começo da noite, local pouco movimentado."),
    ("Jardim Paulista", " FURTO ", "Furto de bicicleta presa na grade do prédio, categoria digitada com caixa e espaços."),
    ("Santo Amaro", "furto", "Furto de placa de trânsito na avenida principal, sinalização ficou prejudicada."),
]
TA = "Poste apagado na rua da escola, a calçada fica escura e perigosa à noite."
TB = "Golpe do falso boleto sendo enviado por mensagem a moradores do bairro."
# (bairro, categoria, texto, lat, lon): cada um cai num motivo de revisão (ou duplicado)
OUTROS = [
    ("Santana", "iluminação", TA, None, None), ("SANTANA", "iluminação", TA.upper(), None, None),
    (" santana ", "iluminação", "  " + TA + "  ", None, None),
    ("Liberdade", "golpe digital", TB, None, None), ("liberdade", "golpe digital", TB.lower(), None, None),
    # texto curto
    ("Lapa", "furto", "", None, None), ("Sé", "iluminação", "luz apagada", None, None),
    ("Brás", "outro", "sem iluminação", None, None),
    # bairro inválido
    ("Atlântida", "furto", "Furto de fiação elétrica em rua sem saída, aconteceu na semana passada.", None, None),
    ("", "roubo", "Roubo de celular na calçada em frente ao mercado, por volta das sete da noite.", None, None),
    ("Narnia", "outro", "Buraco grande na calçada da avenida, pedestres desviam pela rua.", None, None),
    # categoria inválida
    ("Santana", "barulho", "Música muito alta na praça até tarde, difícil dormir nos dias de semana.", None, None),
    ("Tatuapé", "assalto", "Assalto a pedestre na rua lateral à estação, houve duas ocorrências recentes.", None, None),
    # coordenada fora de SP / não numérica
    ("Santana", "furto", "Furto de celular no ponto de ônibus, vale atenção no fim da tarde.", "-22.9068", "-43.1729"),
    ("Pinheiros", "roubo", "Roubo de bicicleta próximo ao parque, ocorrência no início da manhã.", "-22.9056", "-47.0608"),
    ("Mooca", "outro", "Buraco grande na via principal, ônibus desviam e causam congestionamento.", "n/d", "-46.5990"),
    # possível dado pessoal no texto
    ("Pinheiros", "furto", "Fui furtado e registrei o BO com meu CPF, perto do ponto de ônibus da avenida.", None, None),
    ("Bela Vista", "golpe digital", "Quem viu pode ligar no meu telefone, golpe por ligação aqui na Bela Vista.", None, None),
    ("Mooca", "roubo", "Roubo de moto na esquina, me chamem no Whats depois das 18h para dar detalhes.", None, None),
    ("Lapa", "furto", "Furto de carga de entrega, me liguem no onze nove oito sete seis cinco quatro três.", None, None),
    # palavra de alerta (acusação a pessoa)
    ("Brás", "furto", "O vizinho do número 40 é um bandido e vive roubando gente na rua.", None, None),
    ("Itaim Bibi", "outro", "Tem um traficante conhecido ali na esquina, vão matar alguém um dia.", None, None),
]


def cpf_invalido(rng):
    d = [rng.randint(0, 9) for _ in range(9)]
    for n in (9, 10):
        s = sum(v * (n + 1 - i) for i, v in enumerate(d)) % 11
        d.append(0 if s < 2 else 11 - s)
    d[-1] = (d[-1] + 1) % 10  # último dígito trocado: inválido de propósito
    s = "".join(map(str, d))
    return f"{s[:3]}.{s[3:6]}.{s[6:9]}-{s[9:]}"


def montar_linhas():
    rng = random.Random(SEED)
    itens = [(b, c, t, None, None) for b, c, t in VALIDOS] + OUTROS
    rng.shuffle(itens)
    linhas = []
    for i, (b, c, t, lat, lon) in enumerate(itens, 1):
        cx, cy = CENTRO.get(R.norm_bairro(b), CENTRO["SANTANA"])
        lat = lat or f"{cx + rng.uniform(-0.004, 0.004):.6f}"
        lon = lon or f"{cy + rng.uniform(-0.004, 0.004):.6f}"
        carimbo = (f"2026-{rng.randint(6, 9):02d}-{rng.randint(1, 28):02d} "
                   f"{rng.randint(6, 23):02d}:{rng.randint(0, 59):02d}:{rng.randint(0, 59):02d}")
        linhas.append(dict(carimbo_data_hora=carimbo, nome=rng.choice(NOMES), telefone=f"(11) 90000-{i:04d}",
                           cpf=cpf_invalido(rng), bairro=b, categoria=c, latitude=lat, longitude=lon, texto=t,
                           status="", protocolo=""))
    return linhas


def escrever_xlsx(caminho: Path, linhas):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Respostas"
    ws.append(R.COLUNAS_ENTRADA)
    for l in linhas:
        ws.append([l[c] for c in R.COLUNAS_ENTRADA])
    for nome, cab, itens in (("Bairros", "bairro", R.BAIRROS), ("Categorias", "categoria", R.CATEGORIAS)):
        w = wb.create_sheet(nome)
        w.append([cab])
        for v in itens:
            w.append([v])
    for w in wb.worksheets:
        for row in w.iter_rows(min_row=2):
            for c in row:
                c.number_format = "@"  # tudo texto: o robô lê AsText
        w.column_dimensions["A"].width = 22
    ws.column_dimensions["I"].width = 70
    wb.save(caminho)


def main():
    linhas = montar_linhas()
    escrever_xlsx(ROBO / "Data" / "Input" / "relatos_recebidos.xlsx", linhas)
    saida, aprov, cont = R.processar(linhas)
    esp = ROBO / "referencia" / "esperado"
    esp.mkdir(exist_ok=True)
    (esp / "relatos_aprovados.csv").write_text(R.csv_texto(aprov), encoding="utf-8", newline="")
    with open(esp / "status_esperado.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["linha_excel", "status", "protocolo"])
        for i, l in enumerate(saida, 2):
            w.writerow([i, l["status"], l["protocolo"]])
    (esp / "resumo_execucao.txt").write_text(R.resumo(cont, saida), encoding="utf-8", newline="")
    print((esp / "resumo_execucao.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
