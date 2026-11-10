"""Configuracao por variavel de ambiente (+ .env local com parser minimo, sem python-dotenv)."""
import os
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# Catalogo consultado em 09/11/2026; todos ':free' e com suporte a response_format. Confirme com o comando `modelos`.
MODELOS_PADRAO = [
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
    "nvidia/nemotron-3.5-super-vl:free",
]


def carregar_env(caminho: Path = RAIZ / ".env") -> None:
    """Le KEY=valor linha a linha; variavel ja definida no ambiente tem prioridade."""
    if not caminho.exists():
        return
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        os.environ.setdefault(chave.strip(), valor.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Config:
    chave: str
    modelos: tuple
    temperatura: float = 0.2
    max_tokens: int = 2000
    timeout: int = 90
    json_mode: bool = True
    backoff: tuple = (1, 2, 4)  # esperas (s) entre tentativas no mesmo modelo, so p/ 429/5xx/rede


def carregar(modelo: str | None = None) -> Config:
    carregar_env()
    e = os.environ.get
    lista = modelo or e("ZONARI_LLM_MODELOS") or ",".join(MODELOS_PADRAO)
    return Config(
        chave=e("OPENROUTER_API_KEY", "").strip(),
        modelos=tuple(m.strip() for m in lista.split(",") if m.strip()),
        temperatura=float(e("ZONARI_LLM_TEMPERATURA", "0.2")),
        max_tokens=int(e("ZONARI_LLM_MAX_TOKENS", "2000")),
        timeout=int(e("ZONARI_LLM_TIMEOUT", "90")),
        json_mode=e("ZONARI_LLM_JSON_MODE", "1") != "0",
    )
