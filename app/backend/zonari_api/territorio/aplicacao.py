"""Casos de uso de território: score e nível, carga da semente e leitura para o mapa.
Recebe a Session por parâmetro. A contagem de pontos vem de atencao.aplicacao (import dentro da função)."""
import csv
from pathlib import Path

import h3 as h3_lib
from sqlalchemy import select
from sqlalchemy.orm import Session

from zonari_api.compartilhado.geo import H3_RES
from zonari_api.territorio import dominio
from zonari_api.territorio.infra import Hexagono


class HexagonoNaoEncontrado(Exception):
    pass


def _base_de(db: Session, h3: str) -> tuple[float, bool]:
    """(base, estimado): base da semente, ou média dos vizinhos se a célula está fora dela e tem >= 3 com dados."""
    hexo = db.get(Hexagono, h3)
    if hexo:
        return hexo.score_base, False
    estimada = _base_estimada(db, h3)
    return (0.0, False) if estimada is None else (estimada, True)


def score_de(db: Session, h3: str) -> tuple[float, str]:
    from zonari_api.atencao import aplicacao as atencao_app

    base, _ = _base_de(db, h3)
    confirmados, com_morador = atencao_app.confirmados_com_morador_por_h3(db, [h3]).get(h3, (0, 0))
    valor = dominio.score(base, confirmados, com_morador)
    return valor, dominio.nivel(valor)


def carregar_semente(db: Session, caminho_csv: Path) -> int:
    """Upsert por h3 (idempotente), em lote: uma query lê os existentes. Devolve quantos hexágonos distintos o CSV trouxe."""
    with open(caminho_csv, encoding="utf-8-sig", newline="") as arq:
        por_h3 = {d["h3"]: d for d in (dominio.linha_semente(linha) for linha in csv.DictReader(arq))}
    # ponytail: lê a tabela inteira; filtrar com IN(...) se a semente passar de alguns milhares de linhas.
    existentes = {h.h3: h for h in db.scalars(select(Hexagono))}
    for h3, dados in por_h3.items():
        existente = existentes.get(h3)
        if existente is None:
            db.add(Hexagono(**dados))
        else:
            for campo, valor in dados.items():
                setattr(existente, campo, valor)
    db.commit()
    return len(por_h3)


def _base_estimada(db: Session, h3: str) -> float | None:
    """Célula fora da semente: média das bases dos vizinhos da semente com base > 0 (sem propagar estimativas)."""
    anel = h3_lib.grid_ring(h3, 1)
    bases = db.scalars(select(Hexagono.score_base).where(Hexagono.h3.in_(anel), Hexagono.score_base > 0))
    return dominio.estimar_base(list(bases))


def listar(db: Session) -> list[dict]:
    """Hexágonos com score > 0: os da semente, os com pontos confirmados e os estimados pela vizinhança (uma passada em memória)."""
    from zonari_api.atencao import aplicacao as atencao_app

    confirmados = atencao_app.confirmados_com_morador_por_h3(db)
    hexagonos = {h.h3: h for h in db.scalars(select(Hexagono))}
    bases_vizinhos: dict[str, list[float]] = {}
    for h3, hexo in hexagonos.items():
        if hexo.score_base > 0:
            for viz in h3_lib.grid_ring(h3, 1):
                if viz not in hexagonos:
                    bases_vizinhos.setdefault(viz, []).append(hexo.score_base)
    estimadas = {h: b for h, v in bases_vizinhos.items() if (b := dominio.estimar_base(v)) is not None}
    saida = []
    for h3 in sorted(set(hexagonos) | set(estimadas) | {h for h, (n, _) in confirmados.items() if n > 0}):
        hexo = hexagonos.get(h3)
        n, com_morador = confirmados.get(h3, (0, 0))
        base = hexo.score_base if hexo else estimadas.get(h3, 0.0)
        valor = dominio.score(base, n, com_morador)
        if valor <= 0:
            continue
        saida.append(
            {
                "h3": h3,
                "score": valor,
                "nivel": dominio.nivel(valor),
                "bos_12m": hexo.bos_12m if hexo else 0,
                "pontos_ativos": n,
                "estimado": hexo is None and h3 in estimadas,
            }
        )
    return saida


def detalhe(db: Session, h3: str, usuario_id: int | None) -> dict:
    """Célula res 9 válida sempre responde: fora da semente e sem pontos vem vazia (score 0)."""
    from zonari_api.atencao import aplicacao as atencao_app

    if not h3_lib.is_valid_cell(h3) or h3_lib.get_resolution(h3) != H3_RES:
        raise HexagonoNaoEncontrado()
    hexo = db.get(Hexagono, h3)
    valor, nivel = score_de(db, h3)
    estimado = _base_de(db, h3)[1]
    return {
        "h3": h3,
        "score": valor,
        "nivel": nivel,
        "bos_12m": hexo.bos_12m if hexo else 0,
        "bos_por_categoria": {
            "furto": hexo.bos_furto if hexo else 0,
            "roubo": hexo.bos_roubo if hexo else 0,
            "contra_pessoa": hexo.bos_contra_pessoa if hexo else 0,
            "outros": hexo.bos_outros if hexo else 0,
        },
        "bairro": hexo.bairro if hexo else None,
        "pontos": atencao_app.pontos_do_hex(db, h3, usuario_id),
        "estimado": estimado,
    }
