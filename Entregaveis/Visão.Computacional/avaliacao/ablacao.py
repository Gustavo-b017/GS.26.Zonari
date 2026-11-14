"""Ablação: compara variantes de pré-processamento (e a falta de correção de perspectiva) sobre o dataset.
Uso: python -m avaliacao.ablacao [--dataset dataset] [--saida resultados]  ->  resultados/ablacao.md + .json"""
import argparse
import json
from pathlib import Path

import cv2

from avaliacao.metricas import CAMPOS, media
from avaliacao.rodar import avaliar_imagem
from pipeline.preprocessamento import PADRAO, VARIANTES

ROTULOS = {"iluminacao": "iluminação", "iluminacao+mediana": "iluminação+mediana",
           "iluminacao+clahe+mediana": "iluminação+CLAHE+mediana", "binaria_adaptativa": "binária adaptativa",
           "binaria_otsu": "binária Otsu"}  # só exibição no .md; chaves do JSON/código não mudam
CONFIGS = {f"pré-proc: {n}": {"variante": n} for n in VARIANTES}
CONFIGS["sem correção de perspectiva (pré-proc padrão)"] = {"variante": PADRAO, "corrigir_perspectiva": False}


def rotulo(nome):
    pre, _, v = nome.partition(": ")
    return f"{pre}: {ROTULOS.get(v, v)}" if v else nome


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="dataset")
    ap.add_argument("--saida", default="resultados")
    a = ap.parse_args()
    ds, saida = Path(a.dataset), Path(a.saida)
    gab = json.loads((ds / "gabarito.json").read_text(encoding="utf-8"))
    imgs = {g["id"]: cv2.imread(str(ds / g["arquivo"])) for g in gab}
    res = {}
    for nome, op in CONFIGS.items():
        ls = [avaliar_imagem(imgs[g["id"]], g, **op)[0] for g in gab]
        res[nome] = {"empresa": media(l["empresa_ok"] for l in ls),
                     "logradouro": media(l["norm"]["logradouro"] for l in ls),
                     "cep": media(l["norm"]["cep"] for l in ls),
                     "endereco_completo": media(all(l["norm"][c] for c in CAMPOS) for l in ls),
                     "h3": media(l["h3_ok"] for l in ls), "tempo_s": media(l["tempo_s"] for l in ls)}
        print(nome, res[nome], flush=True)
    md = ("| Configuração | Identif. empresa | Logradouro | CEP | Endereço completo | H3 | Tempo (s) |\n|---|---|---|---|---|---|---|\n"
          + "\n".join(f"| {rotulo(n)}{' **(padrão)**' if n.endswith(PADRAO) and "perspectiva" not in n else ''} | {r['empresa']:.0%} | {r['logradouro']:.0%} | "
                      f"{r['cep']:.0%} | {r['endereco_completo']:.0%} | {r['h3']:.0%} | {r['tempo_s']:.1f} |" for n, r in res.items()) + "\n")
    (saida / "ablacao.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (saida / "ablacao.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
