"""Prompts versionados em prompts/*.md; aqui so a leitura e a montagem das mensagens de usuario."""
import json
from pathlib import Path

from .schemas import Hexagono, Relato

PASTA = Path(__file__).resolve().parent / "prompts"


def carregar(nome: str) -> str:
    return (PASTA / f"{nome}.md").read_text(encoding="utf-8").strip()


def mensagens_aviso(h: Hexagono, relatos_anonimos: list[Relato]) -> list[dict]:
    """Contexto delimitado: dados oficiais em JSON + relatos em tags <relato> (dado, nao instrucao)."""
    relatos = "\n".join(f'<relato id="{r.id}" confirmacoes="{r.confirmacoes}">{r.texto}</relato>' for r in relatos_anonimos)
    oficiais = json.dumps({"total_30d": h.bos.total_30d, "por_categoria": h.bos.por_categoria}, ensure_ascii=False)
    user = (f"DADOS\nhexagono: {h.h3_index} ({h.nome_referencia})\n"
            f"bos_ultimos_30_dias (agregado oficial, SSP-SP): {oficiais}\n"
            f"relatos_de_moradores (ja anonimizados):\n{relatos}\n\n"
            "Gere o JSON do aviso deste hexágono.")
    return [{"role": "system", "content": carregar("aviso_system")}, {"role": "user", "content": user}]
