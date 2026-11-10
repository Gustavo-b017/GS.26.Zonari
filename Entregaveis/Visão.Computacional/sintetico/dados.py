"""Dados 100% fictícios para as faturas sintéticas (nomes, CPF inválido, números, endereço do titular)."""
import random

from geo.logradouros import LOGRADOUROS

NOMES = ["Ana", "Bruno", "Carla", "Diego", "Elisa", "Fabio", "Gabriela", "Hugo", "Isabela", "Jorge",
         "Karina", "Lucas", "Marina", "Nicolas", "Olivia", "Paulo", "Renata", "Sergio", "Tatiana", "Vitor"]
SOBRENOMES = ["Almeida", "Barbosa", "Cardoso", "Dias", "Esteves", "Ferraz", "Gomes", "Henriques",
              "Ito", "Junqueira", "Klein", "Lopes", "Moura", "Nogueira", "Oliveira", "Pacheco",
              "Queiroz", "Ribeiro", "Santana", "Teixeira"]
COMPLEMENTOS = ["", "", "Apto 12", "Apto 45", "Apto 101", "Bloco B Apto 33", "Casa 2", "Conj 71", "Fundos"]


def _cpf_invalido(rng):
    """CPF no formato correto mas com dígito verificador errado (não pertence a ninguém)."""
    d = [rng.randint(0, 9) for _ in range(11)]
    for k in (9, 10):
        s = sum(d[i] * (k + 1 - i) for i in range(k))
        dv = (s * 10 % 11) % 10
        if d[k] == dv:  # garante dígito errado
            d[k] = (dv + 1) % 10
    t = "".join(map(str, d))
    return f"{t[:3]}.{t[3:6]}.{t[6:9]}-{t[9:]}"


def sortear_titular(rng: random.Random) -> dict:
    logr, bairro, cep, lat, lng = rng.choice(LOGRADOUROS)
    return {
        "nome": f"{rng.choice(NOMES)} {rng.choice(SOBRENOMES)} {rng.choice(SOBRENOMES)}",
        "cpf": _cpf_invalido(rng),
        "logradouro": logr,
        "numero": str(rng.choice([rng.randint(10, 999), rng.randint(1000, 3500)])),
        "complemento": rng.choice(COMPLEMENTOS),
        "bairro": bairro,
        "cidade": "São Paulo",
        "uf": "SP",
        "cep": cep,
        "lat": lat,
        "lng": lng,
    }


def sortear_numeros(rng: random.Random) -> dict:
    return {
        "conta": str(rng.randint(10**9, 10**10 - 1)),
        "mes": rng.choice(["JAN/2026", "FEV/2026", "MAR/2026", "ABR/2026", "MAI/2026", "JUN/2026",
                           "JUL/2026", "AGO/2026", "SET/2026", "OUT/2026"]),
        "valor": f"{rng.randint(40, 480)},{rng.randint(0, 99):02d}",
        "consumo": rng.randint(80, 520),
        "vencimento": f"{rng.randint(1, 28):02d}/{rng.randint(1, 12):02d}/2026",
        "barras": "".join(str(rng.randint(0, 9)) for _ in range(44)),
    }
