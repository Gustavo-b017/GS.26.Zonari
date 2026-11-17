"""Gera (seed fixa) Data/Input/relatos_recebidos.xlsx limpo e o esperado em referencia/esperado/.

Uso: python referencia/gerar_dados.py   (precisa de openpyxl)
Rode de novo para RESETAR a entrada depois de executar o robô (o robô escreve status/protocolo no próprio xlsx).
Dados 100% FICTÍCIOS. Planilha enxuta: uma aba Respostas (data, bairro, categoria, latitude, longitude, texto, status, protocolo).
"""
import csv
import random
from pathlib import Path

import openpyxl

import regras as R

ROBO = Path(__file__).resolve().parent.parent
SEED = 26

CENTRO = {  # centro aproximado do bairro (lat, lon); bairro já no formato do portal (MAIÚSCULO, sem acento)
    "SANTANA": (-23.5013, -46.6256), "BELA VISTA": (-23.5614, -46.6479), "TATUAPE": (-23.5405, -46.5760),
    "BARRA FUNDA": (-23.5267, -46.6649), "LIBERDADE": (-23.5586, -46.6350), "PINHEIROS": (-23.5670, -46.6914),
    "MOOCA": (-23.5605, -46.5990), "LAPA": (-23.5236, -46.7026), "REPUBLICA": (-23.5430, -46.6425),
}

# (bairro, categoria, texto)
APROVADOS = [  # 7: viram APROVADO
    ("SANTANA", "furto", "Furtos de celular perto do ponto de ônibus, vale atenção no fim da tarde."),
    ("BELA VISTA", "iluminação", "Iluminação fraca na travessa ao lado da praça, pedestres pedem manutenção."),
    ("TATUAPE", "perturbação", "Som alto na rua até de madrugada nos fins de semana, vizinhos incomodados."),
    ("BARRA FUNDA", "roubo", "Roubo de bicicleta em frente ao terminal, aconteceu duas vezes esta semana."),
    ("LIBERDADE", "golpe digital", "Golpe de falsa central de cartão circulando entre comerciantes da região."),
    ("PINHEIROS", "outro", "Lixo acumulado na esquina há vários dias, a coleta não passou."),
    ("MOOCA", "furto", "Furto de fios de cobre na obra abandonada da esquina, local fica deserto à noite."),
]
CURTOS = [  # 2: REVISAO: texto curto
    ("LAPA", "furto", "carro sumiu"),
    ("REPUBLICA", "iluminação", "luz apagada"),
]
PESSOAIS = [  # 3: REVISAO: dado pessoal
    ("PINHEIROS", "furto", "Fui furtado e registrei o BO com meu CPF, perto do ponto de ônibus da avenida."),
    ("BELA VISTA", "golpe digital", "Quem viu pode ligar no meu telefone, golpe por ligação aqui na Bela Vista."),
    ("MOOCA", "roubo", "Roubo de moto na esquina, me chamem no Whats depois das 18h para dar detalhes."),
]


def montar_linhas():
    rng = random.Random(SEED)
    itens = APROVADOS + CURTOS + PESSOAIS
    rng.shuffle(itens)
    linhas = []
    for b, c, t in itens:
        cx, cy = CENTRO[b]
        linhas.append(dict(data=f"2026-{rng.randint(6, 9):02d}-{rng.randint(1, 28):02d}", bairro=b, categoria=c,
                           latitude=f"{cx + rng.uniform(-0.004, 0.004):.6f}",
                           longitude=f"{cy + rng.uniform(-0.004, 0.004):.6f}", texto=t, status="", protocolo=""))
    return linhas


def escrever_xlsx(caminho: Path, linhas):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Respostas"
    ws.append(R.COLUNAS_ENTRADA)
    for l in linhas:
        ws.append([l[c] for c in R.COLUNAS_ENTRADA])
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.number_format = "@"  # tudo texto: o robô lê AsText
    for col, w in zip("ABCDEFGH", (12, 16, 16, 12, 12, 70, 24, 12)):
        ws.column_dimensions[col].width = w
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
