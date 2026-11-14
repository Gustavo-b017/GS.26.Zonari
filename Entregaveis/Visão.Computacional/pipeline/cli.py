"""CLI: python -m pipeline.cli foto.jpg [--salvar-corrigida saida.png] [--texto]"""
import argparse
import json

import cv2

from geo.geocodificar import geocodificar, h3_index
from pipeline.executar import processar_arquivo


def main():
    ap = argparse.ArgumentParser(description="OCR de comprovante de residência (Zonari)")
    ap.add_argument("imagem")
    ap.add_argument("--salvar-corrigida", help="grava a imagem com perspectiva corrigida")
    ap.add_argument("--texto", action="store_true", help="inclui o texto bruto do OCR")
    a = ap.parse_args()
    r = processar_arquivo(a.imagem)
    corrigida = r.pop("imagem_corrigida")
    r.pop("bbox_endereco")
    r.pop("intermediarios", None)
    if a.salvar_corrigida:
        cv2.imwrite(a.salvar_corrigida, corrigida)
    if not a.texto:
        r.pop("texto_bruto")
    geo = geocodificar(r["endereco_titular"]) if r["endereco_titular"] else None
    r["geocodificacao_sugerida"] = geo and {**geo, "h3_index": h3_index(geo["lat"], geo["lng"])}
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
