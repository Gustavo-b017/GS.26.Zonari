"""Recuperacao sem vetor (estilo da aula de contexto longo): relevancia por IDF + dedup de frases.

Base = base_conhecimento/*.md, um trecho por secao '## '. id do trecho = 'arquivo.md#Secao'.
"""
import math
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from .config import RAIZ

PASTA_BASE = RAIZ / "base_conhecimento"
STOP = set("""para por com que qual quais como onde quando seu sua seus suas meu minha tem ter ser esta este esse essa isso
mas nao sim ele ela voce voces pode posso fazer faco fica ficam sobre entre muito mais uma uns umas dos das nos nas aos
pela pelo quem foi sao ainda tambem ate cada depois antes quero preciso precisa precisam""".split())


@dataclass(frozen=True)
class Trecho:
    id: str
    texto: str


def termos(texto: str) -> set[str]:
    """Minusculas sem acento, >=3 letras, sem stopwords, radical de 5 letras (cadastro ~ cadastrar)."""
    sem = unicodedata.normalize("NFD", texto.lower())
    sem = "".join(c for c in sem if unicodedata.category(c) != "Mn")
    return {t[:5] for t in re.findall(r"[a-z0-9]{3,}", sem) if t not in STOP}


def carregar_base(pasta: Path = PASTA_BASE) -> list[Trecho]:
    trechos = []
    for arq in sorted(pasta.glob("*.md")):
        for bloco in re.split(r"^## ", arq.read_text(encoding="utf-8"), flags=re.M)[1:]:
            titulo, _, corpo = bloco.partition("\n")
            trechos.append(Trecho(f"{arq.name}#{titulo.strip()}", f"{titulo.strip()}\n{corpo.strip()}"))
    return trechos


def _idf(base_termos: list[set[str]]) -> dict[str, float]:
    n = len(base_termos)
    df: dict[str, int] = {}
    for ts in base_termos:
        for t in ts:
            df[t] = df.get(t, 0) + 1
    return {t: math.log((n + 1) / (d + 1)) + 1 for t, d in df.items()}


def deduplicar_frases(trechos: list[Trecho]) -> list[Trecho]:
    """Remove frase ja incluida em trecho anterior (mesma regra da aula: dedup por frase normalizada)."""
    vistas, saida = set(), []
    for t in trechos:
        novas = []
        for f in re.split(r"(?<=[.!?])\s+|\n", t.texto):
            chave = " ".join(sorted(termos(f)))
            if f.strip() and (not chave or chave not in vistas):
                vistas.add(chave)
                novas.append(f.strip())
        saida.append(Trecho(t.id, "\n".join(novas)))
    return saida


def recuperar(pergunta: str, base: list[Trecho], k: int = 3, min_cobertura: float = 0.4) -> list[Trecho]:
    """Top-k por soma de IDF dos termos em comum. Vazio se o melhor trecho cobre < min_cobertura da pergunta
    (termo fora da base pesa como o mais raro): evita chamar o LLM para pergunta sem relacao com o Zonari."""
    ts_base = [termos(t.texto) for t in base]
    idf = _idf(ts_base)
    q = termos(pergunta)
    if not q:
        return []
    peso_max = math.log(len(base) + 1) + 1
    total = sum(idf.get(t, peso_max) for t in q)
    # termo no titulo da secao conta em dobro (titulo resume o assunto do trecho)
    titulos = [termos(tr.texto.splitlines()[0]) for tr in base]
    pontos = sorted(((sum(idf[t] for t in q & ts) + sum(idf[t] for t in q & tit), tr)
                     for ts, tit, tr in zip(ts_base, titulos, base)), key=lambda x: -x[0])
    if not pontos or pontos[0][0] / total < min_cobertura:
        return []
    return deduplicar_frases([t for p, t in pontos[:k] if p > 0])
