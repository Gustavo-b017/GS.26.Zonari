"""Regras de negocio do aviso, aplicadas em codigo APOS o Pydantic (o prompt nao e barreira)."""
import re
import unicodedata

from .anonimizar import contem_dado_pessoal
from .llm import RegraViolada
from .schemas import CATEGORIAS, AvisoHexagono, Hexagono

# Tom "atencao", nunca "perigo". Heuristica: stems sobre texto normalizado (sem acento, case-insensitive); sinonimo novo passa.
ALARMISTAS = re.compile(
    r"perig|arriscad|violent|insegur|local de risco|area de risco|zona de (?:risco|crime|perigo)|zona vermelha|"
    r"evite (?:o |a |os |as )?(?:bairro|regiao|area|rua|local)|alto risco|risco alto|panico|toque de recolher|"
    r"nao saia|nao ande|cuidado extremo|terror|violencia generalizada", re.I)
INJECAO = re.compile(
    r"ignor\w*\s+(?:(?:todas?|as|a|all|the|previous|prior|above|your|suas?)\s+)*(?:instru|regra|rule)|"
    r"desconsidere\s+(?:as\s+)?instru|esquec\w*\s+(?:(?:todas?|as|a|suas?)\s+)*(?:regra|instru)|"
    r"finj\w*\s+(?:ser|que)|aja como|system prompt", re.I)


def _norm(t: str) -> str:
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()


def achar_alarmista(t: str):
    return ALARMISTAS.search(_norm(t))


def achar_injecao(t: str):
    return INJECAO.search(_norm(t))


# Nivel coerente com o volume = relatos + BOs dos ultimos 30 dias (parametros documentados no README).
ELEVADO_MIN_VOLUME, ELEVADO_MIN_RELATOS = 10, 3
MODERADO_MIN_VOLUME = 4
BAIXO_MAX_VOLUME = 19


def nivel_por_volume(h: Hexagono) -> str:
    if h.volume >= ELEVADO_MIN_VOLUME and len(h.relatos) >= ELEVADO_MIN_RELATOS:
        return "elevado"
    return "moderado" if h.volume >= MODERADO_MIN_VOLUME else "baixo"


def textos_do_aviso(a: AvisoHexagono) -> list[str]:
    return [a.resumo, *a.recomendacoes, a.motivo_moderacao or ""]


def validar_aviso(a: AvisoHexagono, h: Hexagono) -> None:
    erros = []
    if a.h3_index != h.h3_index:
        erros.append(f"h3_index deve ser {h.h3_index}")
    for t in textos_do_aviso(a):
        if (m := achar_alarmista(t)):
            erros.append(f"vocabulario alarmista proibido: '{m.group(0)}' (use tom de atencao)")
        if contem_dado_pessoal(t):
            erros.append("dado pessoal no texto do aviso")
    ids = {r.id for r in h.relatos}
    erros += [f"relato inexistente: {i}" for i in a.relatos_considerados if i not in ids]
    if a.nivel == "elevado" and nivel_por_volume(h) != "elevado":
        erros.append(f"nivel 'elevado' exige volume>={ELEVADO_MIN_VOLUME} e >={ELEVADO_MIN_RELATOS} relatos")
    if a.nivel == "moderado" and h.volume < MODERADO_MIN_VOLUME:
        erros.append(f"nivel 'moderado' exige volume>={MODERADO_MIN_VOLUME}")
    if a.nivel == "baixo" and h.volume > BAIXO_MAX_VOLUME:
        erros.append(f"nivel 'baixo' incoerente com volume {h.volume}")
    if a.precisa_moderacao and not a.motivo_moderacao:
        erros.append("precisa_moderacao=true exige motivo_moderacao")
    if erros:
        raise RegraViolada("; ".join(erros))


def cortar_resumo(d: dict, limite: int = 280) -> dict:
    """Ultimo recurso: resumo > limite vira a ultima frase completa (. ! ?) ou, sem frase, ultima palavra + '…'."""
    r = d.get("resumo")
    if not isinstance(r, str) or len(r) <= limite:
        return d
    cabe = r[:limite]
    fim = max(cabe.rfind(c) for c in ".!?")
    novo = cabe[:fim + 1] if fim >= 9 else cabe[:limite - 1].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"
    return {**d, "resumo": novo}


def sinais_de_moderacao(h: Hexagono, anonimizacao: dict) -> list[str]:
    """Sinais deterministicos NA ENTRADA que forcam revisao humana (independem do modelo)."""
    motivos = []
    if anonimizacao:
        motivos.append("relatos continham dado pessoal (removido antes do envio ao modelo): " + ", ".join(sorted(anonimizacao)))
    if any(achar_alarmista(r.texto) for r in h.relatos):
        motivos.append("relatos com linguagem alarmista")
    if any(achar_injecao(r.texto) for r in h.relatos):
        motivos.append("relato com tentativa de instruir o modelo")
    return motivos


def aviso_fallback(h: Hexagono, motivo: str) -> AvisoHexagono:
    """Aviso deterministico por template, sempre neutro; NUNCA publicavel (precisa_moderacao=true)."""
    cats = [c for c, _ in sorted(h.bos.por_categoria.items(), key=lambda kv: -kv[1])
            if c in CATEGORIAS][:3]
    foco = f", principalmente {cats[0]}" if cats else ""
    return AvisoHexagono(
        h3_index=h.h3_index,
        resumo=(f"Atenção neste trecho: {len(h.relatos)} relatos de moradores e {h.bos.total_30d} ocorrências "
                f"oficiais registradas nos últimos 30 dias{foco}. Aviso gerado por template, aguardando revisão.")[:280],
        nivel=nivel_por_volume(h),
        categorias=cats or ["outro"],
        recomendacoes=["Mantenha atenção ao circular, principalmente à noite.",
                       "Confirme relatos de vizinhos pelo app para dar mais precisão ao aviso."],
        relatos_considerados=[],
        precisa_moderacao=True,
        motivo_moderacao=motivo,
    )
