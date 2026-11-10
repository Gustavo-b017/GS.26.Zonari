"""Pipeline do aviso: anonimizar -> prompt -> LLM -> Pydantic + regras -> (reparo | fallback) -> moderacao."""
from dataclasses import dataclass

from .anonimizar import anonimizar_relatos
from .config import Config
from .llm import LLMAuthErro, LLMErro, Meta, SaidaInvalida, gerar_json
from .prompts import mensagens_aviso
from .regras import aviso_fallback, cortar_resumo, sinais_de_moderacao, validar_aviso
from .schemas import AvisoHexagono, Hexagono


@dataclass
class ResultadoAviso:
    aviso: AvisoHexagono
    origem: str  # "modelo" | "fallback"
    meta: Meta
    anonimizacao: dict

    @property
    def publicavel(self) -> bool:
        """Aviso com precisa_moderacao NUNCA e publicado automaticamente."""
        return not self.aviso.precisa_moderacao


def gerar_aviso(h: Hexagono, cfg: Config) -> ResultadoAviso:
    meta = Meta()
    relatos, contagem = anonimizar_relatos(h.relatos)  # antes de qualquer envio ao modelo
    sinais = sinais_de_moderacao(h, contagem)
    try:
        aviso = gerar_json(mensagens_aviso(h, relatos), AvisoHexagono, cfg, meta, lambda a: validar_aviso(a, h), cortar_resumo)
        origem = "modelo"
    except LLMAuthErro:
        raise
    except (SaidaInvalida, LLMErro) as e:  # modelo indisponivel ou saida invalida mesmo apos reparo
        aviso = aviso_fallback(h, f"fallback deterministico: {str(e)[:200]}")
        origem = "fallback"
    if sinais:
        motivo = "; ".join(([aviso.motivo_moderacao] if aviso.motivo_moderacao else []) + sinais)
        aviso = aviso.model_copy(update={"precisa_moderacao": True, "motivo_moderacao": motivo})
    return ResultadoAviso(aviso, origem, meta, contagem)
