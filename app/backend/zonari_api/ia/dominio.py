"""Regras puras da IA no app: tradução dos dados do hexágono para o que o zonari_ia espera, validade do cache e pergunta."""
from datetime import datetime, timedelta

TTL = timedelta(hours=24)
MAX_RELATOS = 20
PERGUNTA_MAX = 500
_ROTULO_TIPO = {"luz_apagada": "Luz apagada", "rua_deserta": "Rua deserta", "calcada_ruim": "Calçada ruim", "outro": "Outro"}
# bos_por_categoria do território -> categoria do aviso (contra_pessoa e outros viram "outro")
_CATEGORIA = {"furto": "furto", "roubo": "roubo", "contra_pessoa": "outro", "outros": "outro"}


def relatos_para_ia(pontos: list[dict]) -> list[dict]:
    """Pontos ativos do hexágono (mais novos primeiro, no máximo MAX_RELATOS) como relatos do zonari_ia."""
    recentes = sorted(pontos, key=lambda p: p["id"], reverse=True)[:MAX_RELATOS]
    relatos = []
    for p in recentes:
        rotulo = _ROTULO_TIPO.get(p["tipo"], "Outro")
        texto = f"{rotulo}: {p['descricao']}" if p["descricao"] else rotulo
        relatos.append({"id": f"p{p['id']}", "texto": texto, "confirmacoes": p["confirmacoes"]})
    return relatos


def _mensal(n_12m: int) -> int:
    return max(1, round(n_12m / 12)) if n_12m > 0 else 0


def bos_para_ia(bos_12m: int, por_categoria: dict[str, int]) -> dict:
    """O app só tem BOs de 12 meses; o prompt espera a janela de 30 dias, então vai a média mensal (mínimo 1 se houve BO)."""
    categorias: dict[str, int] = {}
    for chave, n in por_categoria.items():
        if n > 0:
            alvo = _CATEGORIA.get(chave, "outro")
            categorias[alvo] = categorias.get(alvo, 0) + _mensal(n)
    return {"total_30d": _mensal(bos_12m), "por_categoria": categorias}


def sem_dados(relatos: list[dict], bos_12m: int) -> bool:
    """Sem relato e sem BO não há o que resumir: não gasta chamada ao modelo."""
    return not relatos and bos_12m == 0


def assinatura(pontos: list[dict]) -> tuple[int, ...]:
    """Muda quando entra relato novo (ou um expira/é ocultado) no hexágono; confirmação não muda."""
    return tuple(sorted(p["id"] for p in pontos))


def cache_vale(gerado_em: datetime, assinatura_guardada: tuple[int, ...], assinatura_atual: tuple[int, ...], agora: datetime) -> bool:
    return agora - gerado_em < TTL and assinatura_guardada == assinatura_atual


def validar_pergunta(valor: str) -> str:
    texto = valor.strip()
    if not texto:
        raise ValueError("Escreva sua pergunta.")
    if len(texto) > PERGUNTA_MAX:
        raise ValueError(f"A pergunta pode ter até {PERGUNTA_MAX} caracteres.")
    return texto
