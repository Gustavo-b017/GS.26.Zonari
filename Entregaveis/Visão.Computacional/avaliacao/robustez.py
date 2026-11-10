"""Robustez fora da distribuição: regera faturas com o gerador PARAMETRIZADO (monkeypatch temporário; o gerador e o dataset
versionado não mudam) e mede o pipeline. Seed fixa; N pequeno (3 por empresa por variante), então é indício, não estatística.
Uso: python -m avaliacao.robustez [--n 3] [--saida resultados]  ->  resultados/robustez.json + robustez.md"""
import argparse
import json
import random
from contextlib import contextmanager
from pathlib import Path

import cv2
import h3
import numpy as np
from PIL import ImageFont

from avaliacao.metricas import campo_norm
from geo.geocodificar import geocodificar, h3_index
from pipeline.executar import processar
from sintetico import comum, foto, layouts
from sintetico.dados import sortear_numeros, sortear_titular

ANC = {"ENDEREÇO DA INSTALAÇÃO": "LOCAL ATENDIDO", "LOCAL DE CONSUMO": "IMÓVEL ATENDIDO", "Endereço do imóvel:": "Imóvel:",
       "Dados de cobrança": "Titular da conta", "Endereço de cobrança:": "Receber em:"}
NEG = {"POSTO DE ATENDIMENTO": "ONDE PAGAR", "AGÊNCIA DE ATENDIMENTO MAIS PRÓXIMA": "PAGUE AQUI",
       "Central de atendimento e correspondência": "Fale conosco", "Sede:": "Endereço corporativo:"}
# nível -> (jitter dos cantos, rotação máx graus, sombra, blur, ruído, qualidade jpeg), mesmo formato de foto.NIVEIS
NIVEIS_EXTRA = {"angulo15": (0.10, 15, 0.45, 1.5, 12, 55), "angulo25": (0.12, 25, 0.50, 2.0, 14, 50)}
VARIANTES = {
    "controle (seed novo)": {},
    "âncoras positivas renomeadas": {"subs": ANC},
    "âncoras negativas renomeadas": {"subs": NEG},
    "fonte Calibri": {"fonte": ("calibri.ttf", "calibrib.ttf")},
    "fonte Courier New (monoespaçada)": {"fonte": ("cour.ttf", "courbd.ttf")},
    "resolução 55%": {"escala": 0.55},
    "resolução 40%": {"escala": 0.40},
    "ângulo 15° + jitter 10% + ruído": {"nivel": "angulo15"},
    "ângulo 25° + jitter 12%": {"nivel": "angulo25"},
}


def _fonte_de(reg, bold):
    return lambda tam, negrito=False: ImageFont.truetype(bold if negrito else reg, tam)


def _traduzir(subs):
    def tr(s):
        for a, b in subs.items():
            s = s.replace(a, b)
        return s
    return tr


@contextmanager
def parametrizado(cfg):
    """Troca temporariamente texto/fonte/níveis do gerador e restaura tudo ao sair."""
    orig = (layouts.texto, layouts.linhas, comum.fonte, dict(foto.NIVEIS))
    try:
        if "subs" in cfg:
            tr = _traduzir(cfg["subs"])
            layouts.texto = lambda d, xy, s, *a, **k: orig[0](d, xy, tr(s), *a, **k)
            layouts.linhas = lambda d, x, y, itens, *a, **k: orig[1](d, x, y, [tr(i) for i in itens], *a, **k)
        if "fonte" in cfg:
            comum.fonte = _fonte_de(*cfg["fonte"])
        foto.NIVEIS.update(NIVEIS_EXTRA)
        yield
    finally:
        layouts.texto, layouts.linhas, comum.fonte = orig[:3]
        foto.NIVEIS.clear()
        foto.NIVEIS.update(orig[3])


def fonte_existe(cfg) -> bool:
    try:
        for f in cfg.get("fonte", ()):
            ImageFont.truetype(f, 20)
        return True
    except OSError:
        return False


def medir(cfg, n, seed=777):
    rng, nrng = random.Random(seed), np.random.default_rng(seed)
    linhas = []
    with parametrizado(cfg):
        for emp, layout in layouts.LAYOUTS.items():
            for i in range(n):
                t, num = sortear_titular(rng), sortear_numeros(rng)
                doc = np.array(layout(t, num, rng))[..., ::-1].copy()
                if "escala" in cfg:
                    doc = cv2.resize(doc, None, fx=cfg["escala"], fy=cfg["escala"], interpolation=cv2.INTER_AREA)
                nivel = cfg.get("nivel") or ["leve", "media", "forte"][i % 3]
                jpeg, _ = foto.fotografar(doc, nrng, nivel)
                r = processar(cv2.imdecode(np.frombuffer(jpeg, np.uint8), 1))
                hip = r["endereco_titular"] or {}
                geo = geocodificar(hip) if hip else None
                linhas.append({"empresa": emp, "empresa_ok": r["empresa"] == emp,
                               "log_num_cep": all(campo_norm(t[c], hip.get(c, "")) for c in ("logradouro", "numero", "cep")),
                               "h3_ok": bool(geo) and h3_index(geo["lat"], geo["lng"]) == h3.latlng_to_cell(t["lat"], t["lng"], 9)})
    return {"n": len(linhas), **{k: float(np.mean([l[k] for l in linhas])) for k in ("empresa_ok", "log_num_cep", "h3_ok")}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3, help="imagens por empresa por variante")
    ap.add_argument("--saida", default="resultados")
    a = ap.parse_args()
    res, pulou = {}, []
    for nome, cfg in VARIANTES.items():
        if not fonte_existe(cfg):
            print(f"AVISO: fonte de '{nome}' não existe neste sistema; variante pulada")
            pulou.append(nome)
            continue
        res[nome] = medir(cfg, a.n)
        print(f"{nome:36s} {res[nome]}", flush=True)
    saida = Path(a.saida)
    (saida / "robustez.json").write_text(json.dumps({"variantes": res, "puladas": pulou, "seed": 777}, ensure_ascii=False, indent=1), encoding="utf-8")
    md = ("| Variante | N | Empresa | Logradouro+número+CEP | H3 |\n|---|---|---|---|---|\n"
          + "\n".join(f"| {n} | {r['n']} | {r['empresa_ok']:.0%} | {r['log_num_cep']:.0%} | {r['h3_ok']:.0%} |" for n, r in res.items()) + "\n")
    (saida / "robustez.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
