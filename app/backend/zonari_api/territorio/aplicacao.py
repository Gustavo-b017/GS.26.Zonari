"""Casos de uso de território: score e nível, carga da semente e leitura para o mapa.
Recebe a Session por parâmetro. A contagem de pontos vem de atencao.aplicacao (import dentro da função)."""
import csv
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from zonari_api.territorio import dominio
from zonari_api.territorio.infra import Hexagono


class HexagonoNaoEncontrado(Exception):
    pass


def score_de(db: Session, h3: str) -> tuple[float, str]:
    from zonari_api.atencao import aplicacao as atencao_app

    base = db.scalar(select(Hexagono.score_base).where(Hexagono.h3 == h3)) or 0.0
    confirmados = atencao_app.confirmados_ativos_por_h3(db, [h3]).get(h3, 0)
    valor = dominio.score(base, confirmados)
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


def listar(db: Session) -> list[dict]:
    """Todos os hexágonos com score > 0: os da semente e os que só têm pontos confirmados."""
    from zonari_api.atencao import aplicacao as atencao_app

    confirmados = atencao_app.confirmados_ativos_por_h3(db)
    hexagonos = {h.h3: h for h in db.scalars(select(Hexagono))}
    saida = []
    for h3 in sorted(set(hexagonos) | {h for h, n in confirmados.items() if n > 0}):
        hexo = hexagonos.get(h3)
        n = confirmados.get(h3, 0)
        valor = dominio.score(hexo.score_base if hexo else 0.0, n)
        if valor <= 0:
            continue
        saida.append(
            {
                "h3": h3,
                "score": valor,
                "nivel": dominio.nivel(valor),
                "bos_90d": hexo.bos_90d if hexo else 0,
                "pontos_ativos": n,
            }
        )
    return saida


def detalhe(db: Session, h3: str, usuario_id: int | None) -> dict:
    from zonari_api.atencao import aplicacao as atencao_app

    hexo = db.get(Hexagono, h3)
    pontos = atencao_app.pontos_do_hex(db, h3, usuario_id)
    if hexo is None and not pontos:
        raise HexagonoNaoEncontrado()
    valor = dominio.score(hexo.score_base if hexo else 0.0, atencao_app.confirmados_ativos_por_h3(db, [h3]).get(h3, 0))
    return {
        "h3": h3,
        "score": valor,
        "nivel": dominio.nivel(valor),
        "bos_90d": hexo.bos_90d if hexo else 0,
        "bos_por_categoria": {
            "furto": hexo.bos_furto if hexo else 0,
            "roubo": hexo.bos_roubo if hexo else 0,
            "contra_pessoa": hexo.bos_contra_pessoa if hexo else 0,
            "outros": hexo.bos_outros if hexo else 0,
        },
        "bairro": hexo.bairro if hexo else None,
        "pontos": pontos,
    }
