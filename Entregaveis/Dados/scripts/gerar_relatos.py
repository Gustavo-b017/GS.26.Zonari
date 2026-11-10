"""Gera amostras/relatos_ficticios.csv: relatos de moradores FICTÍCIOS (o MVP ainda não existe). Seed fixa, sem dado pessoal."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 2026
BAIRROS = {  # centroides aproximados (bairro, não endereço)
    "SE": (-23.5505, -46.6333), "LIBERDADE": (-23.5588, -46.6358), "PINHEIROS": (-23.5670, -46.6910),
    "ITAIM BIBI": (-23.5850, -46.6780), "MOOCA": (-23.5590, -46.5990), "SANTANA": (-23.5000, -46.6250),
    "VILA MARIANA": (-23.5890, -46.6340), "CONSOLACAO": (-23.5560, -46.6620), "BOM RETIRO": (-23.5300, -46.6370),
    "LAPA": (-23.5230, -46.7020), "TATUAPE": (-23.5400, -46.5760), "SANTO AMARO": (-23.6540, -46.7080),
    "BRAS": (-23.5440, -46.6180), "CAMPO BELO": (-23.6230, -46.6680),
}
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


def gerar(destino: Path, n: int = 150) -> None:
    rnd = random.Random(SEED)
    cats = [c for c, p in PESOS.items() for _ in range(p)]
    with open(destino, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["relato_id", "bairro", "latitude", "longitude", "categoria", "data", "texto", "confirmacoes"])
        for i in range(1, n + 1):
            bairro = rnd.choice(list(BAIRROS))
            lat, lon = BAIRROS[bairro]
            cat = rnd.choice(cats)
            dia = date(2025, 8, 1) + timedelta(days=rnd.randint(0, 135))
            w.writerow([f"rel-{i:04d}", bairro, round(lat + rnd.uniform(-0.004, 0.004), 6),
                        round(lon + rnd.uniform(-0.004, 0.004), 6), cat, dia.isoformat(),
                        rnd.choice(TEXTOS[cat]), rnd.randint(0, 8)])


if __name__ == "__main__":
    gerar(Path(__file__).resolve().parent.parent / "amostras" / "relatos_ficticios.csv")
