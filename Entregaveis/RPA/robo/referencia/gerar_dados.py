"""Gera (seed fixa) Data/Input/relatos_recebidos.xlsx + Data/Config/*.csv e calcula as saídas esperadas.

Uso: python gerar_dados.py   (precisa de openpyxl)
Saída esperada em referencia/esperado/ — compare com Data/Output/ depois de rodar o robô.
Todos os dados são FICTÍCIOS: nomes inventados, CPFs com dígito verificador inválido, telefones (11) 90000-00NN.
"""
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
]


def cpf_invalido(rng):
    d = [rng.randint(0, 9) for _ in range(9)]
    for n in (9, 10):  # dígitos verificadores corretos...
        s = sum(v * (n + 1 - i) for i, v in enumerate(d)) % 11
        d.append(0 if s < 2 else 11 - s)
    d[-1] = (d[-1] + 1) % 10  # ...com o último trocado: inválido de propósito
    s = "".join(map(str, d))
    return f"{s[:3]}.{s[3:6]}.{s[6:9]}-{s[9:]}"


def montar_linhas():
    rng = random.Random(SEED)
    itens = []

    def add(bairro, cat, texto, lat=None, lon=None, carimbo=None):
        centro = CENTRO.get(R.normalizar_bairro(bairro), CENTRO["SANTANA"])
        itens.append(dict(bairro=bairro, categoria=cat, texto=texto, lat=lat, lon=lon, carimbo=carimbo, c=centro))

    for b, c, t in VALIDOS:
        add(b, c, t)
    # duplicados: grupo A (3x, variando caixa/pontuação/grafia do bairro) e grupo B (2x)
    ta = "Poste apagado na rua da escola, a calçada fica escura e perigosa à noite."
    add("Santana", "iluminação", ta)
    add("SANTANA", "iluminação", ta.upper())
    add(" santana ", "iluminação", ta.replace(",", " -").rstrip("."))
    tb = "Golpe do falso boleto sendo enviado por WhatsApp a moradores do bairro."
    add("Liberdade", "golpe digital", tb)
    add("liberdade", "golpe digital", tb + " ")
    # CPF/telefone dentro do texto: mascarar, nunca descartar
    add("Pinheiros", "furto", "Fui furtado e o BO saiu no meu CPF 123.456.789-00, perto do ponto de ônibus da avenida.")
    add("Bela Vista", "golpe digital", "Quem viu pode ligar no (11) 90000-0004, golpe por telefone aqui na Bela Vista.")
    add("Mooca", "roubo", "Roubo de moto na esquina, testemunhas podem falar comigo no 11 90000-0005 depois das 18h.")
    add("Lapa", "furto", "Furto de carga de entrega, me chamem no 11 90000-0006 ou cite o CPF 98765432100 se precisar.")
    # bairro inválido / vazio
    add("Atlântida", "furto", "Furto de fiação elétrica em rua sem saída, aconteceu na semana passada.")
    add("", "roubo", "Roubo de celular na calçada em frente ao mercado, por volta das sete da noite.")
    # categoria inválida
    add("Santana", "barulho", "Música muito alta na praça até tarde, difícil dormir nos dias de semana.")
    add("Tatuapé", "assalto", "Assalto a pedestre na rua lateral à estação, houve duas ocorrências recentes.")
    # coordenada fora da caixa de SP / inválida
    add("Santana", "furto", "Furto de celular no ponto de ônibus, vale atenção no fim da tarde.", "-22.9068", "-43.1729")
    add("Pinheiros", "roubo", "Roubo de bicicleta próximo ao parque, ocorrência no início da manhã.", "-22.9056", "-47.0608")
    add("Mooca", "outro", "Buraco grande na via principal, ônibus desviam e causam congestionamento.", "n/d", "-46.5990")
    # texto vazio ou curto
    add("Lapa", "furto", "")
    add("Sé", "iluminação", "luz apagada")
    add("Brás", "outro", "sem iluminação")
    # palavra de alerta (acusação a pessoa): revisão humana
    add("Brás", "furto", "O vizinho do número 40 é um bandido e vive roubando gente na rua.")
    add("Itaim Bibi", "outro", "Tem um traficante conhecido ali na esquina, vão matar alguém um dia.")
    # carimbo ilegível: erro de processamento
    add("Santo Amaro", "furto", "Furto de placa de trânsito na avenida principal, sinalização ficou prejudicada.",
        carimbo="ontem à noite")
    add("Ipiranga", "outro", "Calçada alagada em dia de chuva fraca, drenagem entupida na esquina.", carimbo="")
    rng.shuffle(itens)

    linhas = []
    for i, it in enumerate(itens, 1):
        cx, cy = it["c"]
        lat = it["lat"] if it["lat"] is not None else f"{cx + rng.uniform(-0.004, 0.004):.6f}"
        lon = it["lon"] if it["lon"] is not None else f"{cy + rng.uniform(-0.004, 0.004):.6f}"
        carimbo = it["carimbo"] if it["carimbo"] is not None else (
            f"2026-{rng.randint(6, 9):02d}-{rng.randint(1, 28):02d} "
            f"{rng.randint(6, 23):02d}:{rng.randint(0, 59):02d}:{rng.randint(0, 59):02d}")
        linhas.append(dict(carimbo_data_hora=carimbo, nome=rng.choice(NOMES), telefone=f"(11) 90000-{i:04d}",
                           cpf=cpf_invalido(rng), bairro=it["bairro"], categoria=it["categoria"],
                           latitude=lat, longitude=lon, texto=it["texto"]))
    return linhas


def escrever_config(cfg_dir: Path):
    cfg_dir.mkdir(parents=True, exist_ok=True)

    def w(nome, linhas):
        (cfg_dir / nome).write_text("\n".join(linhas) + "\n", encoding="utf-8", newline="")

    w("Config.csv", ["chave,valor", *[f"{k},{v}" for k, v in R.CONFIG.items()]])
    w("bairros_validos.csv", ["valor", *R.BAIRROS])
    w("categorias_validas.csv", ["valor", *R.CATEGORIAS])
    w("palavras_alerta.csv", ["valor", *R.ALERTA])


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
    wb.save(caminho)


def main():
    linhas = montar_linhas()
    escrever_config(ROBO / "Data" / "Config")
    escrever_xlsx(ROBO / "Data" / "Input" / "relatos_recebidos.xlsx", linhas)
    aprov, rev, lidos = R.processar(linhas)
    esp = ROBO / "referencia" / "esperado"
    esp.mkdir(exist_ok=True)
    R.escrever_csv(esp / "relatos_aprovados.csv", aprov, R.COLUNAS_SAIDA)
    R.escrever_csv(esp / "relatos_revisao.csv", rev, R.COLUNAS_SAIDA + ["motivo"])
    (esp / "resumo_execucao.txt").write_text(R.montar_resumo(lidos, aprov, rev), encoding="utf-8", newline="")
    print((esp / "resumo_execucao.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
