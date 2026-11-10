"""Evidência etapa a etapa (padrão do CP1 da aula): mostra cada passo do pipeline na ordem, com máscaras, regiões,
critério de descarte e saída. Reaproveita o pipeline (perspectiva.mascaras + executar.processar), sem lógica própria.
Uso: python -m avaliacao.etapas [--dataset dataset/amostra] [--saida resultados]  ->  resultados/etapas_<empresa>.png"""
import argparse
import textwrap
from pathlib import Path

import cv2
import matplotlib
import matplotlib.pyplot as plt
import numpy as np

from pipeline import ocr, perspectiva
from pipeline.executar import processar

EMPRESAS = ("enel", "sabesp", "claro")
NOMES_MASCARA = {"fundo": "máscara: fundo (Lab)", "canny": "bordas: Canny", "otsu": "máscara: Otsu"}


def _rgb(img):
    return cv2.cvtColor(img, cv2.COLOR_GRAY2RGB) if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def _quad(img, cantos):
    saida = img.copy()
    if cantos is not None:
        cv2.polylines(saida, [np.int32(cantos)], True, (0, 220, 0), max(4, img.shape[1] // 250))
        for c in cantos:
            cv2.circle(saida, tuple(int(v) for v in c), max(10, img.shape[1] // 100), (0, 0, 255), -1)
    return saida


def _caixas(prep, palavras):
    """Caixas do image_to_data: verde = palavra usada na extração, vermelho = conf < CONF_MIN_LINHA (descartada)."""
    saida = _rgb(prep)
    for p in palavras:
        cor = (0, 160, 0) if p["conf"] >= ocr.CONF_MIN_LINHA else (220, 0, 0)
        cv2.rectangle(saida, (p["x"], p["y"]), (p["x"] + p["w"], p["y"] + p["h"]), cor, 2)
    return saida


def _destacar(corrigida, bboxes):
    saida = corrigida.copy()
    for x, y, w, h in bboxes:
        cv2.rectangle(saida, (x - 6, y - 6), (x + w + 6, y + h + 6), (0, 160, 0), 5)
    return saida


def _texto_candidatos(r, n=4):
    linhas = [f"Empresa: {r['empresa']} ({r['confianca_empresa']:.2f}) | "
              f"confiança do endereço {r['confianca_endereco']:.2f} | vence o maior score"]
    for i, c in enumerate(r["candidatos"][:n], 1):
        estado = "ACEITO    " if i == 1 else "DESCARTADO"
        motivo = "; ".join(c["motivos"]) or "sem âncora"
        linhas.append(f"#{i} {estado} score {c['score']:+.1f}  [{motivo}]")
        linhas.append("      " + textwrap.shorten(c["texto"], 100))
    return "\n".join(linhas)


def figura(img, titulo="") -> plt.Figure:
    """Figura 3x3 + faixa de texto: original, 3 máscaras, quadrilátero, corrigida, pré-processada, caixas do OCR, saída."""
    r = processar(img)
    peq, _, masks = perspectiva.mascaras(img)
    metodo = r["perspectiva"]["metodo"]
    inter = r["intermediarios"]
    conf = np.mean([p["conf"] for p in inter["palavras"]]) if inter["palavras"] else 0
    paineis = [
        ("1. foto original", _rgb(img)),
        *[(f"2. {NOMES_MASCARA[k]}" + (" (vence)" if k == metodo else ""), m) for k, m in masks.items()],
        (f"3. quadrilátero (método {metodo})", _rgb(_quad(img, None if r["perspectiva"]["cantos"] is None
                                                                                       else np.array(r["perspectiva"]["cantos"])))),
        ("4. página corrigida (A4)", _rgb(r["imagem_corrigida"])),
        ("5. pré-processada", _rgb(inter["preprocessada"])),
        (f"6. OCR: {len(inter['palavras'])} palavras, conf. {conf:.0f}\n(vermelho: conf < {ocr.CONF_MIN_LINHA}, descartada)",
         _caixas(inter["preprocessada"], inter["palavras"])),
        ("7. saída: endereço do titular", _rgb(_destacar(r["imagem_corrigida"], r["bbox_endereco"]))),
    ]
    fig = plt.figure(figsize=(12, 16), dpi=100)
    grade = fig.add_gridspec(4, 3, height_ratios=[1, 1, 1, 0.5], hspace=0.12, wspace=0.04, left=0.01, right=0.99, top=0.94, bottom=0.01)
    fig.suptitle(titulo, fontsize=13, fontweight="bold", y=0.985)
    for (nome, im), pos in zip(paineis, [(l, c) for l in range(3) for c in range(3)]):
        ax = fig.add_subplot(grade[pos])
        ax.imshow(im, cmap="gray" if im.ndim == 2 else None)
        ax.set_title(nome, fontsize=11)
        ax.axis("off")
    ax = fig.add_subplot(grade[3, :])
    ax.axis("off")
    ax.text(0, 1, "8. extração: candidatos de endereço, score e motivo\n" + _texto_candidatos(r), va="top", family="monospace", fontsize=11)
    return fig


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="dataset/amostra")
    ap.add_argument("--saida", default="resultados")
    ap.add_argument("--sufixo", default="02_forte", help="imagem de cada empresa (distorção forte = mais ilustrativa)")
    a = ap.parse_args()
    matplotlib.use("Agg")
    for e in EMPRESAS:
        caminho = Path(a.dataset) / f"{e}_{a.sufixo}.jpg"
        fig = figura(cv2.imread(str(caminho)), f"Pipeline etapa a etapa: {caminho.name}")
        destino = Path(a.saida) / f"etapas_{e}.png"
        fig.savefig(destino)
        plt.close(fig)
        print("salvo", destino)


if __name__ == "__main__":
    main()
