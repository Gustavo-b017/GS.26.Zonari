"""Avalia o pipeline sobre o dataset sintético.
Uso: python -m avaliacao.rodar [--dataset dataset] [--saida resultados] [--exemplos 6]
Gera resultados/metricas.json, resultados/metricas.md e resultados/exemplos/*.png (antes x depois)."""
import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np

from avaliacao.metricas import CAMPOS, agregar, campo_exato, campo_norm, cer, iou_quad
from geo.geocodificar import geocodificar, h3_index
from pipeline.executar import processar


def avaliar_imagem(img, g: dict, **opcoes):
    t0 = time.perf_counter()
    r = processar(img, **opcoes)
    tempo = time.perf_counter() - t0
    ref, hip = g["titular"], r["endereco_titular"] or {}
    geo = geocodificar(hip) if hip else None
    cantos = r["perspectiva"]["cantos"]
    iou = iou_quad(g["cantos"], cantos) if cantos else None
    # erro máximo entre cantos detectados e reais, relativo à diagonal da imagem corrigida (critério de sucesso: <= 2%)
    erro_cantos = (max(np.linalg.norm(np.array(a) - np.array(b)) for a, b in zip(g["cantos"], cantos))
                   / np.hypot(*img.shape[:2])) if cantos else None
    linha = {
        "id": g["id"], "empresa": g["empresa"], "distorcao": g["distorcao"], "tempo_s": tempo,
        "empresa_ok": r["empresa"] == g["empresa"], "empresa_prev": r["empresa"],
        "perspectiva_ok": erro_cantos is not None and erro_cantos <= 0.02, "iou": iou,
        "exato": {c: campo_exato(ref[c], hip.get(c, "")) for c in CAMPOS},
        "norm": {c: campo_norm(ref[c], hip.get(c, "")) for c in CAMPOS},
        "cer": {"logradouro": cer(ref["logradouro"], hip.get("logradouro", "")),
                "endereco": cer(" ".join(str(ref[c]) for c in CAMPOS), " ".join(str(hip.get(c, "")) for c in CAMPOS))},
        "h3_ok": bool(geo) and h3_index(geo["lat"], geo["lng"]) == g["h3"],
        "endereco_extraido": hip, "confianca_endereco": r["confianca_endereco"],
    }
    return linha, r


def desenhar_exemplo(original, r, destino: Path):
    """Painel antes (foto) x depois (corrigida com o endereço do titular destacado)."""
    depois = r["imagem_corrigida"].copy()
    for x, y, w, h in r["bbox_endereco"]:
        cv2.rectangle(depois, (x - 6, y - 6), (x + w + 6, y + h + 6), (0, 160, 0), 4)
    alt = 800
    a = cv2.resize(original, (int(original.shape[1] * alt / original.shape[0]), alt))
    d = cv2.resize(depois, (int(depois.shape[1] * alt / depois.shape[0]), alt))
    cv2.imwrite(str(destino), np.hstack([a, np.full((alt, 20, 3), 255, np.uint8), d]))


def tabela_md(res: dict) -> str:
    def lin(nome, m):
        c = m["acc_campo_normalizado"]
        return (f"| {nome} | {m['n']} | {m['acc_empresa']:.0%} | {m['perspectiva_ok']:.0%} | {c['logradouro']:.0%} | "
                f"{c['numero']:.0%} | {c['cep']:.0%} | {m['acc_endereco_completo_normalizado']:.0%} | "
                f"{m['cer_medio_endereco']:.3f} | {m['acc_h3']:.0%} | {m['tempo_medio_s']:.1f} |")
    cab = ("| Grupo | N | Identif. empresa | Perspectiva (erro de canto <= 2%) | Logradouro | Número | CEP | Endereço completo | CER médio | H3 | Tempo (s) |\n"
           "|---|---|---|---|---|---|---|---|---|---|---|\n")
    partes = [cab + lin("**Geral**", res["geral"])]
    for tit, chave in (("Empresa", "por_empresa"), ("Distorção", "por_distorcao")):
        partes.append(f"\n| {tit} | N | Identif. empresa | Perspectiva | Logradouro | Número | CEP | Endereço completo | CER médio | H3 | Tempo (s) |\n"
                      + "|---|---|---|---|---|---|---|---|---|---|---|\n"
                      + "\n".join(lin(k, v) for k, v in res[chave].items()))
    return "\n".join(partes) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="dataset")
    ap.add_argument("--saida", default="resultados")
    ap.add_argument("--exemplos", type=int, default=1, help="painéis antes/depois salvos por empresa")
    a = ap.parse_args()
    ds, saida = Path(a.dataset), Path(a.saida)
    (saida / "exemplos").mkdir(parents=True, exist_ok=True)
    gab = json.loads((ds / "gabarito.json").read_text(encoding="utf-8"))
    linhas, salvos = [], {}
    for g in gab:
        img = cv2.imread(str(ds / g["arquivo"]))
        linha, r = avaliar_imagem(img, g)
        linhas.append(linha)
        if salvos.get(g["empresa"], 0) < a.exemplos and g["distorcao"] == "forte":  # N painéis por empresa
            desenhar_exemplo(img, r, saida / "exemplos" / f"{g['id']}.png")
            salvos[g["empresa"]] = salvos.get(g["empresa"], 0) + 1
        print(f"{g['id']:<20} empresa={'ok' if linha['empresa_ok'] else linha['empresa_prev']:<8} "
              f"persp={'ok' if linha['perspectiva_ok'] else 'FALHA':<5} end={'ok' if all(linha['norm'].values()) else 'x':<3} "
              f"h3={'ok' if linha['h3_ok'] else 'x'}")
    grupo = lambda chave: {k: agregar([l for l in linhas if l[chave] == k]) for k in sorted({l[chave] for l in linhas})}
    res = {"geral": agregar(linhas), "por_empresa": grupo("empresa"), "por_distorcao": grupo("distorcao"), "imagens": linhas}
    (saida / "metricas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    (saida / "metricas.md").write_text(tabela_md(res), encoding="utf-8")
    print("\n" + tabela_md(res))


if __name__ == "__main__":
    main()
