"""Gera amostras/relatos_ficticios.csv: relatos de moradores FICTÍCIOS (o MVP ainda não existe). Seed fixa, sem dado pessoal."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

import h3

SEED = 2026
# hexágonos H3 res 9 reais da gold (maiores volumes de BO da capital, maio/2026): os relatos caem em hexágonos que existem nela
HEXAGONOS = [
    ("BOM RETIRO", "89a8100c333ffff"), ("BARRA FUNDA", "89a8100cc6bffff"), ("PINHEIROS", "89a8100e80fffff"),
    ("REPUBLICA", "89a8100c173ffff"), ("SANTANA", "89a8100dd0bffff"), ("CONSOLACAO", "89a8100c197ffff"),
    ("REPUBLICA", "89a8100c147ffff"), ("SE", "89a8100c02fffff"), ("BELA VISTA", "89a8100c523ffff"),
    ("JARDIM PAULISTA", "89a8100ea5bffff"), ("MORUMBI", "89a81005317ffff"), ("TATUAPE", "89a8100d153ffff"),
    ("LIBERDADE", "89a8100c00fffff"), ("BRAS", "89a8100c227ffff"),
]
# janelas de 90 dias: dado real (maior data da silver = 2026-09-30) e amostra de testes (maior data = 2025-12-30)
JANELAS = [(date(2026, 6, 1), date(2026, 9, 30), 100), (date(2025, 10, 2), date(2025, 12, 30), 50)]
JITTER = 0.0004  # graus (~40 m): cabe dentro do hexágono (raio interno ~150 m)
TEXTOS = {
    "furto": ["Furtos de celular acontecendo com frequência perto do ponto de ônibus, vale atenção no fim da tarde.",
              "Pessoas relatam furto de objetos em carros estacionados nesta quadra."],
    "roubo": ["Relatos de roubo de bicicleta na ciclovia desta região, convém redobrar a atenção.",
              "Moradores comentam roubo de celular na saída do metrô em horário de pico."],
    "iluminação": ["Poste apagado há alguns dias na esquina, a calçada fica escura à noite.",
                   "Iluminação fraca na travessa ao lado da praça, pedestres pedem manutenção."],
    "perturbação": ["Som alto em bar até de madrugada, vizinhos relatam dificuldade para dormir.",
                    "Movimento de festa na rua toda sexta, com barulho até tarde."],
    "golpe digital": ["Moradores receberam mensagens falsas de entrega pedindo dados, atenção a links desconhecidos.",
                      "Grupo do bairro alerta sobre golpe do falso pagamento por aplicativo."],
    "outro": ["Calçada com buraco grande perto da escola, pedestres desviam pela rua.",
              "Lixo acumulado na esquina há vários dias, a coleta não passou."],
}
PESOS = {"furto": 5, "roubo": 3, "iluminação": 3, "perturbação": 2, "golpe digital": 1, "outro": 2}


def gerar(destino: Path) -> None:
    rnd = random.Random(SEED)
    cats = [c for c, p in PESOS.items() for _ in range(p)]
    datas = [i + timedelta(days=d) for i, f, n in JANELAS for d in (rnd.randint(0, (f - i).days) for _ in range(n))]
    with open(destino, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["relato_id", "bairro", "latitude", "longitude", "categoria", "data", "texto", "confirmacoes"])
        for i, dia in enumerate(datas, 1):
            bairro, cel = rnd.choice(HEXAGONOS)
            lat, lon = h3.cell_to_latlng(cel)
            cat = rnd.choice(cats)
            w.writerow([f"rel-{i:04d}", bairro, round(lat + rnd.uniform(-JITTER, JITTER), 6),
                        round(lon + rnd.uniform(-JITTER, JITTER), 6), cat, dia.isoformat(), rnd.choice(TEXTOS[cat]), rnd.randint(0, 8)])


if __name__ == "__main__":
    gerar(Path(__file__).resolve().parent.parent / "amostras" / "relatos_ficticios.csv")
