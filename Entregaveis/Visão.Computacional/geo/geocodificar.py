"""Endereço -> lat/lng -> índice H3.

1) Tabela local curada (geo/logradouros.py): por CEP + logradouro, ou logradouro aproximado (fuzzy).
2) Fallback opcional Nominatim (OpenStreetMap), DESLIGADO por padrão: ZONARI_NOMINATIM=1 para ligar.
   Envia só logradouro/número/cidade/UF (nunca nome ou documento) com User-Agent genérico.

Limitação: a tabela cobre só ~40 logradouros e dá o ponto do centro da rua (não do número da porta);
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


def buscar_tabela(logradouro: str, cep: str = ""):
    """Retorna (linha da tabela, nivel) ou (None, None). nivel: cep+logradouro | logradouro | cep."""
    cep = (cep or "").replace(" ", "")
    por_cep = [l for l in LOGRADOUROS if l[2] == cep]
    if por_cep and _sim(logradouro, por_cep[0][0]) >= 0.6:
        return por_cep[0], "cep+logradouro"
    melhor = max(LOGRADOUROS, key=lambda l: _sim(logradouro, l[0]))
    if _sim(logradouro, melhor[0]) >= 0.85:
        return melhor, "logradouro"
    if por_cep:
        return por_cep[0], "cep"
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
    linha, nivel = buscar_tabela(e.get("logradouro", ""), e.get("cep", ""))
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
