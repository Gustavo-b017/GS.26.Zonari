"""Contratos Pydantic: entrada (hexagono), saida do aviso e saida do bot."""
from typing import Literal, get_args

from pydantic import BaseModel, Field

Categoria = Literal["furto", "roubo", "golpe digital", "iluminação", "perturbação", "outro"]
CATEGORIAS = get_args(Categoria)
Nivel = Literal["baixo", "moderado", "elevado"]


class Relato(BaseModel):
    id: str
    texto: str
    confirmacoes: int = 0


class BOs(BaseModel):
    """Agregados de BO do hexagono (virao do pipeline de Dados; aqui, fictícios)."""
    total_30d: int
    por_categoria: dict[str, int] = {}


class Hexagono(BaseModel):
    h3_index: str
    nome_referencia: str
    bos: BOs
    relatos: list[Relato]

    @property
    def volume(self) -> int:
        return len(self.relatos) + self.bos.total_30d


class AvisoHexagono(BaseModel):
    h3_index: str
    resumo: str = Field(min_length=10, max_length=280)
    nivel: Nivel
    categorias: list[Categoria]
    recomendacoes: list[str] = Field(max_length=3)
    relatos_considerados: list[str]
    precisa_moderacao: bool
    motivo_moderacao: str | None = None


class RespostaBot(BaseModel):
    resposta: str = Field(min_length=1, max_length=1200)
    fontes: list[str]
    confianca: Literal["alta", "media", "baixa"]
    fora_do_escopo: bool
