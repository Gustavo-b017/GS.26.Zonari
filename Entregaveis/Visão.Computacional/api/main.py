"""API FastAPI do OCR de comprovante (contrato HTTP/JSON consumido pelo MVP do Zonari).

POST /comprovantes/ocr        foto -> empresa + endereço do titular SUGERIDO + candidatos (nada é gravado)
POST /comprovantes/confirmar  endereço confirmado/corrigido pelo usuário -> valida -> lat/lng + h3_index
GET  /health, GET /           (/ serve a página de demonstração)

LGPD: a imagem é decodificada em memória e descartada ao fim da requisição (nunca vai a disco nem a log).
"""
import base64
import io
from pathlib import Path
from typing import Literal

import cv2
import h3
import numpy as np
from PIL import Image
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from geo.geocodificar import H3_RES, geocodificar, h3_index
from pipeline.executar import processar
from pipeline.validar import normalizar_cep, validar

LIMITE_BYTES = 10 * 1024 * 1024
LIMITE_MEGAPIXELS = 25_000_000  # mesmo limite do MVP (moradia/infra.py)
app = FastAPI(title="Zonari - OCR de comprovante de residência", version="1.0")


class EnderecoConfirmado(BaseModel):
    logradouro: str
    numero: str
    complemento: str = ""
    bairro: str = ""
    cidade: str
    uf: str
    cep: str
    origem: Literal["ocr_confirmado", "ocr_corrigido", "digitado"] = "ocr_confirmado"


OBRIGATORIOS = ("logradouro", "numero", "bairro", "cidade", "uf", "cep")
AVISO = "Endereço sugerido por OCR: exige confirmação ou correção do usuário em /comprovantes/confirmar."


def revisao(endereco: dict, confianca: float):
    """(revisao_reforcada, aviso): reforçada se confiança < 0,70 ou algum campo obrigatório veio vazio."""
    vazios = [c for c in OBRIGATORIOS if not (endereco or {}).get(c)]
    motivos = ([f"campo(s) vazio(s): {', '.join(vazios)}"] if vazios else []) + (["confiança baixa"] if confianca < 0.7 else [])
    return bool(motivos), AVISO + (f" Revisão reforçada ({'; '.join(motivos)})." if motivos else "")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def pagina():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.post("/comprovantes/ocr")
def ocr(imagem: UploadFile = File(...), texto_bruto: bool = False):
    dados = imagem.file.read(LIMITE_BYTES + 1)
    if len(dados) > LIMITE_BYTES:
        raise HTTPException(413, "imagem maior que 10 MB")
    try:  # dimensões pelo cabeçalho (lazy), antes do decode completo
        largura, altura = Image.open(io.BytesIO(dados)).size
    except Exception:
        largura = altura = 0  # formato desconhecido: segue para o fluxo normal (422)
    if largura * altura > LIMITE_MEGAPIXELS:
        raise HTTPException(413, "imagem muito grande em pixels (máximo 25 megapixels)")
    img = cv2.imdecode(np.frombuffer(dados, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(422, "arquivo não é uma imagem válida (use JPG ou PNG)")
    r = processar(img)
    ok, jpg = cv2.imencode(".jpg", r.pop("imagem_corrigida"), [cv2.IMWRITE_JPEG_QUALITY, 80])
    r.pop("bbox_endereco")
    r.pop("intermediarios")
    if not texto_bruto:
        r.pop("texto_bruto")
    r["imagem_corrigida_base64"] = base64.b64encode(jpg.tobytes()).decode()
    r["revisao_reforcada"], r["aviso"] = revisao(r["endereco_titular"], r["confianca_endereco"])
    return r


@app.post("/comprovantes/confirmar")
def confirmar(e: EnderecoConfirmado):
    campos = e.model_dump(exclude={"origem"})
    campos["uf"] = campos["uf"].strip().upper()
    erros = validar(campos)
    if erros:
        return JSONResponse({"codigo": "endereco_invalido", "erros": erros}, status_code=422)
    campos["cep"] = normalizar_cep(campos["cep"])
    geo = geocodificar(campos)
    if geo is None:
        return JSONResponse({"codigo": "endereco_nao_localizado",
                             "erros": ["Não foi possível localizar o endereço. Confira logradouro e CEP."]}, status_code=422)
    idx = h3_index(geo["lat"], geo["lng"])
    return {
        "endereco": campos, "origem": e.origem, "lat": geo["lat"], "lng": geo["lng"],
        "h3_index": idx, "h3_resolucao": H3_RES,
        "hexagono": [[la, lo] for la, lo in h3.cell_to_boundary(idx)],
        "geocodificacao": {"fonte": geo["fonte"], "nivel": geo["nivel"]},
        "morador_verificavel": True,
    }
