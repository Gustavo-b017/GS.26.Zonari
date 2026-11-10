"""Anonimizacao dos relatos ANTES de qualquer envio ao modelo (LGPD: minimizacao).

Heuristica de 11 digitos sem pontuacao: DDD valido + 9 + 8 digitos = celular ([TELEFONE]); qualquer outro vira [CPF].
Limitacao: regex + heuristica de nomes. Nome sem marcador ("Fulano mexeu no portao"), apelido, endereco sem
logradouro padrao e dado em imagem NAO sao pegos. Por isso a moderacao humana continua obrigatoria.
"""
import re

from .schemas import Relato

_N = r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+"
# ordem importa: e-mail e CPF antes de telefone (evita casar digitos de um no outro)
PADROES = [
    ("email", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "[EMAIL]"),
    # celular so com digitos (DDD + 9 + 8 digitos) vira telefone; antes do CPF, que tambem tem 11 digitos
    ("telefone", re.compile(r"\b[1-9][1-9]9\d{8}\b"), "[TELEFONE]"),
    ("cpf", re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"), "[CPF]"),
    ("placa", re.compile(r"\b[A-Za-z]{3}[-\s]?\d{4}\b|\b[A-Za-z]{3}[-\s]?\d[A-Za-z]\d{2}\b"), "[PLACA]"),
    ("telefone", re.compile(r"(?:\+?55\s?)?(?:\(?\d{2}\)?\s?)?9?\d{4}[-\s]?\d{4}\b"), "[TELEFONE]"),
]
# "Sr. Carlos Almeida", "Dona Maria", "Seu Zé", "meu vizinho João", "minha vizinha Ana Paula"
# marcador inequivoco (dona, sr., senhor, meu vizinho) aceita 1o nome em qualquer caixa; "seu"/"sua" so antes de palavra
# capitalizada ("seu Zé"), senao "levaram seu celular" perderia o objeto do crime. 2o nome so capitalizado.
NOME = re.compile(
    rf"\b(?:((?i:(?:Sr|Sra|Dr|Dra)\.?|Dona|Senhora?|(?:meu|minha) vizin(?:ho|ha)(?: o| a)?))\s+(?i:[a-záéíóúâêôãõç]+)"
    rf"|((?i:seu|sua))\s+{_N})(?:\s+{_N})?")
NUMERO_ENDERECO = re.compile(r"\b((?:Rua|Av\.?|Avenida|Travessa|Alameda)\s+(?:[\wÀ-ú]+\s+){0,3}[\wÀ-ú]+),?\s+(?:n[ºo°]?\s*)?\d{1,5}\b")


def anonimizar(texto: str) -> tuple[str, dict]:
    contagem = {}
    for nome, rx, marca in PADROES:
        texto, n = rx.subn(marca, texto)
        if n:
            contagem[nome] = contagem.get(nome, 0) + n
    texto, n = NOME.subn(lambda m: f"{m.group(1) or m.group(2)} [PESSOA]", texto)
    if n:
        contagem["nome"] = n
    texto, n = NUMERO_ENDERECO.subn(lambda m: f"{m.group(1).rstrip()}, [Nº]", texto)
    if n:
        contagem["numero_endereco"] = n
    return texto, contagem


def anonimizar_relatos(relatos: list[Relato]) -> tuple[list[Relato], dict]:
    saida, total = [], {}
    for r in relatos:
        texto, c = anonimizar(r.texto)
        saida.append(r.model_copy(update={"texto": texto}))
        for k, v in c.items():
            total[k] = total.get(k, 0) + v
    return saida, total


def contem_dado_pessoal(texto: str) -> bool:
    """Re-checagem na SAIDA do modelo (so padroes estruturados; nome nao e re-checado)."""
    return any(rx.search(texto) for _, rx, _ in PADROES)
