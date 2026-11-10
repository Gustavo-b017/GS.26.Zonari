"""Comando `modelos`: lista os modelos gratuitos do catalogo publico do OpenRouter (nao exige chave)."""
import requests


def listar_gratuitos() -> list[dict]:
    r = requests.get("https://openrouter.ai/api/v1/models", timeout=30)
    r.raise_for_status()
    livres = [m for m in r.json()["data"] if m["id"].endswith(":free")]
    return sorted(livres, key=lambda m: -(m.get("created") or 0))


def imprimir() -> None:
    for m in listar_gratuitos():
        rf = "response_format" in (m.get("supported_parameters") or [])
        print(f"{m['id']:<55} contexto={m.get('context_length', '?'):<8} response_format={'sim' if rf else 'nao'}")
