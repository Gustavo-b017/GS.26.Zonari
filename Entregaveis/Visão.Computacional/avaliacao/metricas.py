"""Funções puras de métrica: CER, comparação normalizada de campos, IoU de quadriláteros, agregação."""
import cv2
import numpy as np

from pipeline.texto import norm

CAMPOS = ("logradouro", "numero", "complemento", "bairro", "cidade", "uf", "cep")


def levenshtein(a: str, b: str) -> int:
    ant = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        atual = [i]
        for j, cb in enumerate(b, 1):
            atual.append(min(ant[j] + 1, atual[j - 1] + 1, ant[j - 1] + (ca != cb)))
        ant = atual
    return ant[-1]


def cer(ref: str, hip: str) -> float:
    """Character error rate = distância de edição / tamanho da referência (campo vazio vs vazio = 0)."""
    return 0.0 if not ref and not hip else levenshtein(ref, hip) / max(len(ref), 1)


def campo_exato(ref, hip) -> bool:
    return str(ref).strip() == str(hip).strip()


def campo_norm(ref, hip) -> bool:
    """Igual sem acento/caixa/espaços extras."""
    return norm(str(ref)) == norm(str(hip))


def iou_quad(a, b) -> float:
    a, b = np.float32(a), np.float32(b)
    inter = cv2.intersectConvexConvex(a, b)[0]
    uniao = cv2.contourArea(a) + cv2.contourArea(b) - inter
    return float(inter / uniao) if uniao > 0 else 0.0


def media(xs):
    xs = list(xs)
    return round(sum(xs) / len(xs), 4) if xs else None


def agregar(linhas: list) -> dict:
    """linhas: resultados por imagem (ver avaliacao/rodar.py). Devolve métricas de um grupo de imagens."""
    return {
        "n": len(linhas),
        "acc_empresa": media(l["empresa_ok"] for l in linhas),
        "perspectiva_ok": media(l["perspectiva_ok"] for l in linhas),
        "iou_medio": media(l["iou"] for l in linhas if l["iou"] is not None),
        "acc_campo_exato": {c: media(l["exato"][c] for l in linhas) for c in CAMPOS},
        "acc_campo_normalizado": {c: media(l["norm"][c] for l in linhas) for c in CAMPOS},
        "acc_endereco_completo_normalizado": media(all(l["norm"][c] for c in CAMPOS) for l in linhas),
        "acc_logradouro+numero+cep": media(all(l["norm"][c] for c in ("logradouro", "numero", "cep")) for l in linhas),
        "cer_medio_logradouro": media(l["cer"]["logradouro"] for l in linhas),
        "cer_medio_endereco": media(l["cer"]["endereco"] for l in linhas),
        "acc_h3": media(l["h3_ok"] for l in linhas),
        "tempo_medio_s": media(l["tempo_s"] for l in linhas),
    }
