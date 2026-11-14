"""OCR com Tesseract (pytesseract, lang por): texto, palavras com confiança e linhas agrupadas."""
import os
import shutil
from pathlib import Path

import pytesseract

_RAIZ = Path(__file__).resolve().parent.parent
# fora do PATH: variável TESSERACT_CMD ou a instalação padrão do Windows (ProgramFiles)
_CAMINHOS_WIN = [os.environ["TESSERACT_CMD"]] if os.environ.get("TESSERACT_CMD") else []
_CAMINHOS_WIN += [str(Path(os.environ[v]) / "Tesseract-OCR" / "tesseract.exe") for v in ("ProgramFiles", "ProgramFiles(x86)") if v in os.environ]


def configurar():
    """Localiza o executável e o idioma por (tessdata local do repo tem prioridade)."""
    if not shutil.which("tesseract"):
        for c in _CAMINHOS_WIN:
            if os.path.exists(c):
                pytesseract.pytesseract.tesseract_cmd = c
                break
        else:
            raise FileNotFoundError("Tesseract não encontrado: veja README (instalação) ou defina TESSERACT_CMD.")
    if (_RAIZ / "tessdata" / "por.traineddata").exists():
        os.environ["TESSDATA_PREFIX"] = str(_RAIZ / "tessdata")


configurar()


CONF_MIN_LINHA = 35  # palavras abaixo disso (ruído de borda/tabela) não entram nas linhas usadas na extração


def _segmentos(ps, folga=1.5):
    """Divide uma linha do Tesseract em colunas quando há vão horizontal > folga x altura do texto
    (com --psm 4, colunas lado a lado viram uma linha só)."""
    seg, saida = [ps[0]], []
    for a, b in zip(ps, ps[1:]):
        if b["x"] - (a["x"] + a["w"]) > folga * max(a["h"], b["h"]):
            saida.append(seg)
            seg = []
        seg.append(b)
    return saida + [seg]


def ler(img, psm=4):
    """Retorna {'texto', 'palavras': [{texto, conf, x, y, w, h, linha}], 'linhas': [...], 'conf_media'}."""
    d = pytesseract.image_to_data(img, lang="por", config=f"--psm {psm}", output_type=pytesseract.Output.DICT)
    palavras = []
    for i, t in enumerate(d["text"]):
        t = t.strip()
        if t and float(d["conf"][i]) >= 0:
            palavras.append({"texto": t, "conf": float(d["conf"][i]), "x": d["left"][i], "y": d["top"][i],
                             "w": d["width"][i], "h": d["height"][i],
                             "linha": (d["block_num"][i], d["par_num"][i], d["line_num"][i])})
    linhas = {}
    for p in (p for p in palavras if p["conf"] >= CONF_MIN_LINHA):
        linhas.setdefault(p["linha"], []).append(p)
    saida = []
    for ps in linhas.values():
        for seg in _segmentos(sorted(ps, key=lambda p: p["x"])):
            x0, y0 = min(p["x"] for p in seg), min(p["y"] for p in seg)
            x1, y1 = max(p["x"] + p["w"] for p in seg), max(p["y"] + p["h"] for p in seg)
            saida.append({"texto": " ".join(p["texto"] for p in seg), "conf": sum(p["conf"] for p in seg) / len(seg),
                          "bbox": (x0, y0, x1 - x0, y1 - y0)})
    saida.sort(key=lambda l: (l["bbox"][1], l["bbox"][0]))
    conf = sum(p["conf"] for p in palavras) / len(palavras) if palavras else 0.0
    return {"texto": "\n".join(l["texto"] for l in saida), "palavras": palavras, "linhas": saida, "conf_media": conf}
