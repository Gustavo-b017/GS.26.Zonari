"""Limitador de tentativas em memória (janela deslizante). Não importa contexto nenhum."""
import math
import threading
import time
from collections import deque

from fastapi import HTTPException

# ponytail: memória do processo; com vários workers/instâncias, mover para Redis ou limite no gateway do Azure.
_registros: dict[str, deque[float]] = {}
_trava = threading.Lock()
_JANELA_MAX_S = 3600  # maior janela usada pelos chamadores; tentativas mais velhas não contam para nenhum
_VARREDURA_S = 60  # chaves vencidas são varridas no máximo a cada 60 s
_TETO_CHAVES = 50_000  # ponytail: acima disso descarta a chave inserida há mais tempo (não é LRU)
_ultima_varredura = float("-inf")


def _podar(chave: str, janela_s: int, agora: float) -> deque[float] | None:
    tentativas = _registros.get(chave)
    if tentativas is None:
        return None
    while tentativas and agora - tentativas[0] >= janela_s:
        tentativas.popleft()
    if not tentativas:
        del _registros[chave]
        return None
    return tentativas


def _varrer(agora: float) -> None:
    global _ultima_varredura
    if agora - _ultima_varredura < _VARREDURA_S:
        return
    _ultima_varredura = agora
    for chave in list(_registros):
        _podar(chave, _JANELA_MAX_S, agora)


def _acrescentar(chave: str, agora: float) -> None:
    if chave not in _registros:
        if len(_registros) >= _TETO_CHAVES:
            del _registros[next(iter(_registros))]
        _registros[chave] = deque()
    _registros[chave].append(agora)


def checar(chave: str, maximo: int, janela_s: int, contar: bool = True) -> None:
    """Levanta 429 se `chave` já tem `maximo` tentativas na janela. Com `contar`, registra a tentativa."""
    agora = time.monotonic()
    with _trava:
        _varrer(agora)
        tentativas = _podar(chave, janela_s, agora)
        if tentativas is not None and len(tentativas) >= maximo:
            espera = math.ceil(janela_s - (agora - tentativas[0]))
            raise HTTPException(
                429,
                "Muitas tentativas. Tente de novo em alguns minutos.",
                headers={"Retry-After": str(espera)},
            )
        if contar:
            _acrescentar(chave, agora)


def registrar(chave: str) -> None:
    """Registra uma tentativa sem checar o limite (ex.: falha de login, depois de `checar(..., contar=False)`)."""
    agora = time.monotonic()
    with _trava:
        _varrer(agora)
        _acrescentar(chave, agora)


def limpar() -> None:
    global _ultima_varredura
    with _trava:
        _registros.clear()
        _ultima_varredura = float("-inf")
