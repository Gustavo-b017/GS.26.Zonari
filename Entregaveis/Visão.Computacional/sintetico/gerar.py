"""Gera o dataset sintético: python -m sintetico.gerar [--por-empresa 15] [--saida dataset] [--seed 42]
Saída: <saida>/<id>.jpg, <saida>/amostra/ (9 imagens versionadas) + <saida>/gabarito.json (empresa, titular estruturado, h3, cantos reais, nível)."""
import argparse
import json
import random
from pathlib import Path

import cv2
import h3
import numpy as np

from sintetico.dados import sortear_numeros, sortear_titular
from sintetico.foto import NIVEIS, fotografar
from sintetico.layouts import LAYOUTS

H3_RES = 9


def gerar(saida: Path, por_empresa: int = 15, seed: int = 42) -> list:
    saida.mkdir(parents=True, exist_ok=True)
    rng, nrng = random.Random(seed), np.random.default_rng(seed)
    niveis = list(NIVEIS)
    gab = []
    for empresa, layout in LAYOUTS.items():
        for i in range(por_empresa):
            t, n = sortear_titular(rng), sortear_numeros(rng)
            nivel = niveis[i % len(niveis)]
            doc = np.array(layout(t, n, rng))[..., ::-1].copy()  # RGB -> BGR
            jpeg, cantos = fotografar(doc, nrng, nivel)
            id_ = f"{empresa}_{i:02d}_{nivel}"
            (saida / f"{id_}.jpg").write_bytes(jpeg)
            gab.append({"id": id_, "arquivo": f"{id_}.jpg", "empresa": empresa, "distorcao": nivel,
                        "titular": {k: t[k] for k in ("logradouro", "numero", "complemento", "bairro",
                                                     "cidade", "uf", "cep", "lat", "lng")},
                        "h3": h3.latlng_to_cell(t["lat"], t["lng"], H3_RES),
                        "cantos": np.round(cantos, 1).tolist()})
    (saida / "gabarito.json").write_text(json.dumps(gab, ensure_ascii=False, indent=1), encoding="utf-8")
    return gab


def amostra(saida: Path, gab: list, por_empresa: int = 3):
    """Copia as primeiras `por_empresa` imagens de cada empresa p/ <saida>/amostra (o que vai no git; ~0,3 MB cada)."""
    pasta = saida / "amostra"
    pasta.mkdir(exist_ok=True)
    escolhidas = [g for e in LAYOUTS for g in [x for x in gab if x["empresa"] == e][:por_empresa]]
    for g in escolhidas:
        (pasta / g["arquivo"]).write_bytes((saida / g["arquivo"]).read_bytes())
    (pasta / "gabarito.json").write_text(json.dumps(escolhidas, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--por-empresa", type=int, default=15)
    ap.add_argument("--saida", default="dataset")
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    g = gerar(Path(a.saida), a.por_empresa, a.seed)
    amostra(Path(a.saida), g)
    print(f"{len(g)} imagens em {a.saida}/ (amostra de 9 em {a.saida}/amostra/)")
