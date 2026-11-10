"""Fixtures: HTTP sempre mockado (sem rede), log em tmp, backoff zerado."""
import json
from pathlib import Path

import pytest
import requests

from zonari_ia import llm
from zonari_ia.config import Config
from zonari_ia.schemas import Hexagono

DADOS = Path(__file__).resolve().parent.parent / "dados"


class Resp:
    def __init__(self, status=200, corpo=None, texto=None):
        self.status_code = status
        self._corpo = corpo if corpo is not None else {
            "choices": [{"message": {"content": texto}}], "usage": {"total_tokens": 42}}

    def json(self):
        if isinstance(self._corpo, Exception):
            raise self._corpo
        return self._corpo


def ok(obj) -> Resp:
    return Resp(texto=obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False))


@pytest.fixture(autouse=True)
def _isolar(monkeypatch, tmp_path):
    monkeypatch.setattr(llm, "ARQUIVO_LOG", tmp_path / "llm.jsonl")
    llm.SEM_RESPONSE_FORMAT.clear()


@pytest.fixture
def cfg():
    return Config(chave="chave-falsa", modelos=("m1", "m2"), json_mode=False, backoff=(0, 0, 0))


@pytest.fixture
def http(monkeypatch):
    """http(r1, r2, ...) enfileira respostas (ou excecoes); devolve a lista de corpos enviados."""
    def instalar(*respostas):
        fila, chamadas = list(respostas), []

        def post(url, json=None, **kw):
            chamadas.append(json)
            r = fila.pop(0)
            if isinstance(r, Exception):
                raise r
            return r
        monkeypatch.setattr(requests, "post", post)
        return chamadas
    return instalar


def carregar_hex(n: int) -> Hexagono:
    return Hexagono.model_validate_json((DADOS / f"hexagono_exemplo_{n}.json").read_text(encoding="utf-8"))


def aviso_valido(h: Hexagono, **extra) -> dict:
    base = {"h3_index": h.h3_index, "resumo": "Atenção à iluminação fraca perto da padaria; movimento normal à noite.",
            "nivel": "baixo", "categorias": ["iluminação"], "recomendacoes": ["Prefira trechos iluminados."],
            "relatos_considerados": [h.relatos[0].id], "precisa_moderacao": False, "motivo_moderacao": None}
    return {**base, **extra}
