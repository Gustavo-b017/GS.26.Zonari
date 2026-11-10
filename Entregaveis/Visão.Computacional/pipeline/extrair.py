"""Extração do endereço do TITULAR: gera candidatos de endereço a partir das linhas do OCR, pontua por
âncoras (positivas por empresa x negativas de sede/agência/central) e estrutura o melhor."""
import math
import re

from pipeline.texto import norm, sem_acento
from pipeline.validar import UFS, CEP_RE

# Âncoras POSITIVAS: rótulos que antecedem o endereço do cliente. Por empresa + genéricas.
ANCORAS = {
    "enel": ["ENDERECO DA INSTALACAO", "INSTALACAO"],
    "sabesp": ["LOCAL DE CONSUMO", "ENDERECO DO IMOVEL"],
    "claro": ["ENDERECO DE COBRANCA", "DADOS DE COBRANCA"],
    "geral": ["ENDERECO DO CLIENTE", "DADOS DO CLIENTE", "LOCAL DE CONSUMO", "ENDERECO DO IMOVEL",
              "ENDERECO DE COBRANCA", "ENDERECO DA INSTALACAO"],
}
# Âncoras NEGATIVAS: endereços que não são do titular.
NEGATIVAS = ["SEDE", "AGENCIA", "ATENDIMENTO", "POSTO", "CENTRAL", "CORRESPONDENCIA", "CNPJ", "FILIAL", "MATRIZ"]

_LOGR = re.compile(r"\b(RUA|AVENIDA|AV|ALAMEDA|AL|TRAVESSA|TRAV|PRACA|ESTRADA|LARGO)\b\.?\s+[A-Z0-9][^,]*?,?\s*\d{1,5}\b")
_COMPL = re.compile(r"^(APTO|AP|APARTAMENTO|BLOCO|BL|CASA|CONJ|CONJUNTO|SALA|FUNDOS|LOJA)\b", re.I)
_SEPARADOR = re.compile(r"\s*\|\s*|\s+[-–—]\s+|\s+/\s+")


def parse_endereco(texto: str) -> dict:
    """Estrutura 'Rua X, 12 - Apto 3 | Bairro | CEP 01234-567 - São Paulo - SP' (ordem dos blocos varia)."""
    segs = [s.strip(" ,.;:") for s in _SEPARADOR.split(texto) if s.strip(" ,.;:")]
    e = dict.fromkeys(("logradouro", "numero", "complemento", "bairro", "cidade", "uf", "cep"), "")
    ultimo = ""
    livres, antes_uf = [], ""  # antes_uf: segmento livre imediatamente antes da UF = cidade ("São Paulo - SP")
    for s in segs:
        m = CEP_RE.search(s)
        if m and not e["cep"]:
            e["cep"] = f"{m.group(1)}-{m.group(2)}"
            s = CEP_RE.sub("", s).replace("CEP", "").replace("Cep", "").strip(" :,.-")
            if not s:
                continue
        if not e["logradouro"] and (mm := (re.match(r"^(.+?)\s*,\s*(\d{1,5}|S/N)\b(.*)$", s) or
                                          re.match(r"^(\D+?)\s+(\d{1,5})\b(.*)$", s))):
            e["logradouro"], e["numero"], resto = mm.group(1).strip(), mm.group(2), mm.group(3).strip(" ,-")
            e["complemento"] = resto
        elif s.upper() in UFS and not e["uf"]:
            e["uf"] = s.upper()
            if livres and livres[-1] == ultimo:
                antes_uf = livres.pop()
        elif _COMPL.match(s) and not e["complemento"]:
            e["complemento"] = s
        else:
            livres.append(s)
        ultimo = s
    e["cidade"] = antes_uf or (livres[1] if len(livres) > 1 else "")
    e["bairro"] = livres[0] if livres else ""
    return e


def _contexto(linhas, i):
    """Texto das 3 linhas acima (próximas verticalmente) + trecho antes do logradouro na própria linha."""
    x, y, w, h = linhas[i]["bbox"]
    acima = [l for l in linhas if 0 < y - l["bbox"][1] < 4.5 * h and abs(l["bbox"][0] - x) < 600][-3:]
    return norm(" ".join(l["texto"] for l in acima))


def candidatos(linhas, empresa="desconhecida"):
    """Lista de candidatos [{'texto','campos','score','confianca_ocr','linhas':[bbox...],'motivos'}], melhor primeiro."""
    ancoras = ANCORAS.get(empresa, []) + ANCORAS["geral"]
    saida, usadas = [], set()
    for i, l in enumerate(linhas):
        m = _LOGR.search(norm(l["texto"]))
        if not m:
            continue
        ini = m.start()
        partes, bboxes, confs = [l["texto"][ini:]], [l["bbox"]], [l["conf"]]
        antes = norm(l["texto"][:ini])
        atual = l
        for _ in range(2):  # até 2 linhas de continuação: bairro / CEP-cidade-UF
            x, y, w, h = atual["bbox"]
            prox = [n for n in linhas if 0.5 * h < n["bbox"][1] - y < 3.2 * h and abs(n["bbox"][0] - x) < 150
                    and not _LOGR.search(norm(n["texto"])) and not re.search(r"\d{15,}|R\$|:", n["texto"])]
            if not prox or CEP_RE.search(" ".join(partes)):
                break
            atual = min(prox, key=lambda n: n["bbox"][1])
            partes.append(atual["texto"]); bboxes.append(atual["bbox"]); confs.append(atual["conf"])
        texto = " | ".join(partes)
        ctx = _contexto(linhas, i) + " " + antes
        motivos, score = [], 0.0
        pos = [a for a in ancoras if a in ctx]
        if pos:
            score += 3; motivos.append(f"âncora positiva: {pos[0].lower()}")
        neg = [n for n in NEGATIVAS if re.search(rf"\b{n}", ctx) or re.search(rf"\b{n}\b", norm(texto))]
        if neg:
            score -= 4; motivos.append(f"âncora negativa: {neg[0].lower()}")
        campos = parse_endereco(texto)
        if CEP_RE.search(texto):
            score += 1; motivos.append("tem CEP")
        if campos["uf"]:
            score += 0.5
        saida.append({"texto": texto, "campos": campos, "score": score, "motivos": motivos,
                      "confianca_ocr": round(sum(confs) / len(confs), 1), "bboxes": bboxes})
    saida.sort(key=lambda c: -c["score"])
    return saida


def confianca(cands) -> float:
    """Confiança 0-1: margem de score entre 1º e 2º (logística) x confiança média do OCR do 1º."""
    if not cands:
        return 0.0
    margem = cands[0]["score"] - (cands[1]["score"] if len(cands) > 1 else cands[0]["score"] - 4)
    return round(1 / (1 + math.exp(-margem / 2)) * cands[0]["confianca_ocr"] / 100, 2)
