"""Endereço -> lat/lng -> índice H3.

1) Tabela local curada (geo/logradouros.py): por CEP + logradouro semelhante, ou logradouro aproximado (fuzzy); cidade/UF devem ser São Paulo/SP.
2) Fallback opcional Nominatim (OpenStreetMap), DESLIGADO por padrão: ZONARI_NOMINATIM=1 para ligar.
   Envia só logradouro/número/cidade/UF (nunca nome ou documento) com User-Agent genérico.

Limitação: a tabela cobre só 42 logradouros e dá o ponto do centro da rua (não do número da porta);
no MVP real o fallback (ou um serviço de geocodificação com CEP) cobre o resto.
"""
import json
import os
import urllib.parse
import urllib.request
from difflib import SequenceMatcher

import h3

from geo.logradouros import LOGRADOUROS
from pipeline.texto import norm

H3_RES = 9
_EXPANDE = {"AV": "AVENIDA", "AV.": "AVENIDA", "R": "RUA", "R.": "RUA", "AL": "ALAMEDA", "AL.": "ALAMEDA"}


def _chave(logradouro: str) -> str:
    t = norm(logradouro).split()
    if t:
        t[0] = _EXPANDE.get(t[0], t[0])
    return " ".join(t)


def _sim(a, b):
    return SequenceMatcher(None, _chave(a), _chave(b)).ratio()


# Limiares de similaridade (SequenceMatcher, 0-1) do logradouro normalizado. Com CEP batendo, 0.75 aceita 1-3 letras
# trocadas pelo OCR em nomes de 12+ caracteres e recusa rua diferente; sem CEP exige 0.85 (mais conservador).
LIMIAR_CEP, LIMIAR_SO_LOGRADOURO = 0.75, 0.85
CIDADE_TABELA, UF_TABELA = "SAO PAULO", "SP"  # a tabela só tem logradouros de São Paulo/SP


def buscar_tabela(logradouro: str, cep: str = "", cidade: str = "", uf: str = ""):
    """Retorna (linha da tabela, nivel) ou (None, None). nivel: cep+logradouro | logradouro.
    Cidade/UF, quando informadas, precisam ser as da tabela; CEP sozinho nunca localiza (o logradouro tem de combinar)."""
    if (cidade and norm(cidade) != CIDADE_TABELA) or (uf and norm(uf) != UF_TABELA):
        return None, None
    cep = (cep or "").replace(" ", "")
    por_cep = [l for l in LOGRADOUROS if l[2] == cep]
    if por_cep and _sim(logradouro, por_cep[0][0]) >= LIMIAR_CEP:
        return por_cep[0], "cep+logradouro"
    melhor = max(LOGRADOUROS, key=lambda l: _sim(logradouro, l[0]))
    if _sim(logradouro, melhor[0]) >= LIMIAR_SO_LOGRADOURO:
        return melhor, "logradouro"
    return None, None


def _nominatim(e: dict):
    q = f"{e['logradouro']}, {e['numero']}, {e['cidade']}, {e['uf']}, Brasil"
    req = urllib.request.Request("https://nominatim.openstreetmap.org/search?format=json&limit=1&q="
                                 + urllib.parse.quote(q), headers={"User-Agent": "zonari-gs-ocr"})
    with urllib.request.urlopen(req, timeout=10) as r:
        d = json.load(r)
    return (float(d[0]["lat"]), float(d[0]["lon"])) if d else None


def geocodificar(e: dict):
    """Retorna {'lat','lng','fonte','nivel','logradouro_canonico'} ou None."""
    linha, nivel = buscar_tabela(e.get("logradouro", ""), e.get("cep", ""), e.get("cidade", ""), e.get("uf", ""))
    if linha:
        return {"lat": linha[3], "lng": linha[4], "fonte": "tabela_local", "nivel": nivel,
                "logradouro_canonico": linha[0]}
    if os.environ.get("ZONARI_NOMINATIM") == "1":
        try:
            p = _nominatim(e)
        except OSError:
            p = None
        if p:
            return {"lat": p[0], "lng": p[1], "fonte": "nominatim", "nivel": "endereco", "logradouro_canonico": None}
    return None


def h3_index(lat: float, lng: float, res: int = H3_RES) -> str:
    return h3.latlng_to_cell(lat, lng, res)
