"""Camada unica de LLM (OpenRouter via requests): retry, fallback de modelo, JSON validado e reparo.

O LLM so propoe; quem decide e a validacao (Pydantic + regras). Nunca eval/exec no texto do modelo.
"""
import json
import re
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone

import requests
from pydantic import ValidationError

from .config import RAIZ, Config

URL = "https://openrouter.ai/api/v1/chat/completions"
ARQUIVO_LOG = RAIZ / "logs" / "llm.jsonl"
SEM_RESPONSE_FORMAT: set[str] = set()  # modelos que recusaram response_format nesta execucao (memoria do processo)


class LLMErro(Exception):
    """Todos os modelos falharam (rede, 429, 5xx, resposta vazia)."""


class LLMAuthErro(LLMErro):
    """401/403 ou chave ausente: sem retry, mensagem clara."""


class RegraViolada(Exception):
    """Regra de negocio violada pela saida (vocabulario, ids, nivel...)."""


class SaidaInvalida(Exception):
    """JSON/schema/regra continuou invalido apos 1 reparo."""


@dataclass
class Meta:
    """Telemetria acumulada de uma operacao (sem conteudo de relato)."""
    modelo: str = ""
    tentativas: int = 0
    latencia_ms: int = 0
    tokens: int = 0
    reparos: int = 0
    falhas: list = field(default_factory=list)


def _log(modelo: str, ok: bool, tentativas: int, latencia_ms: int, tokens: int) -> None:
    try:
        ARQUIVO_LOG.parent.mkdir(exist_ok=True)
        with ARQUIVO_LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "modelo": modelo,
                                "ok": ok, "tentativas": tentativas, "latencia_ms": latencia_ms, "tokens": tokens}) + "\n")
    except OSError:
        pass


def _tentar_modelo(modelo: str, mensagens: list, cfg: Config, meta: Meta) -> str | None:
    """Ate 1 + len(backoff) tentativas. Devolve o texto ou None (esgotou -> proximo modelo)."""
    usar_rf, i = cfg.json_mode and modelo not in SEM_RESPONSE_FORMAT, 0
    while True:
        corpo = {"model": modelo, "messages": mensagens, "temperature": cfg.temperatura, "max_tokens": cfg.max_tokens,
                 "reasoning": {"exclude": True}}  # OpenRouter: nao devolve o raciocinio no content (ainda consome tokens)
        if usar_rf:
            corpo["response_format"] = {"type": "json_object"}
        meta.tentativas += 1
        t0 = time.monotonic()
        motivo = None
        try:
            r = requests.post(URL, json=corpo, timeout=cfg.timeout,
                              headers={"Authorization": f"Bearer {cfg.chave}", "Content-Type": "application/json"})
        except requests.RequestException as e:  # Timeout, ConnectionError, ChunkedEncodingError...: transitorios
            r, motivo = None, type(e).__name__
        meta.latencia_ms += int((time.monotonic() - t0) * 1000)
        if r is not None:
            if r.status_code in (401, 403):
                raise LLMAuthErro(f"OpenRouter recusou a chave (HTTP {r.status_code}). Confira OPENROUTER_API_KEY.")
            if r.status_code == 429 or r.status_code >= 500:
                motivo = str(r.status_code)
            elif r.status_code >= 400:
                if usar_rf:  # modelo/provedor sem response_format: repete sem ele (nao conta como retry)
                    usar_rf = False
                    SEM_RESPONSE_FORMAT.add(modelo)
                    meta.falhas.append(f"{modelo}:{r.status_code}:sem_response_format")
                    continue
                meta.falhas.append(f"{modelo}:{r.status_code}")
                return None
            else:
                try:
                    dados = r.json()
                    if str(((dados.get("error") or {}) if isinstance(dados, dict) else {}).get("code")) in ("401", "403"):
                        raise LLMAuthErro("OpenRouter recusou a chave (erro 401/403 no corpo). Confira OPENROUTER_API_KEY.")
                    texto = dados["choices"][0]["message"]["content"]
                    if not isinstance(texto, str) or not texto.strip():
                        raise ValueError("vazio")
                    meta.tokens += (dados.get("usage") or {}).get("total_tokens") or 0
                    meta.modelo = modelo
                    return texto
                except (ValueError, KeyError, IndexError, TypeError):
                    motivo = "resposta_vazia_ou_sem_choices"
        meta.falhas.append(f"{modelo}:{motivo}")
        if i >= len(cfg.backoff):
            return None
        time.sleep(cfg.backoff[i])
        i += 1


def chamar(mensagens: list, cfg: Config, meta: Meta) -> str:
    """Tenta cada modelo da lista em ordem; levanta LLMErro se todos falharem."""
    if not cfg.chave:
        raise LLMAuthErro("OPENROUTER_API_KEY ausente (variavel de ambiente ou .env).")
    t0, tent0, tok0 = meta.latencia_ms, meta.tentativas, meta.tokens
    for modelo in cfg.modelos:
        texto = _tentar_modelo(modelo, mensagens, cfg, meta)
        _log(modelo, texto is not None, meta.tentativas - tent0, meta.latencia_ms - t0, meta.tokens - tok0)
        if texto is not None:
            return texto
    raise LLMErro("Todos os modelos falharam: " + ", ".join(meta.falhas[-6:]))


def extrair_json(texto: str) -> str:
    """Remove blocos de raciocinio (<think>/<thinking>), cercas de codigo e texto ao redor."""
    texto = re.sub(r"<(think(?:ing)?)>.*?</\1>", "", texto, flags=re.S | re.I)
    m = re.search(r"```(?:json)?\s*(.*?)```", texto, re.S | re.I)
    if m:
        return m.group(1).strip()
    a, b = texto.find("{"), texto.rfind("}")
    return texto[a:b + 1] if 0 <= a < b else texto.strip()


def gerar_json(mensagens: list, modelo_pydantic, cfg: Config, meta: Meta, validar=None, ultimo_recurso=None):
    """chamar -> extrair -> Pydantic -> regras. Falhou: 1 reparo enviando o erro ao modelo; persistiu: `ultimo_recurso(dict)->dict`
    (correcao deterministica, revalidada por Pydantic + regras) e, se ainda invalido, SaidaInvalida."""
    msgs = list(mensagens)
    for reparo in (False, True):
        bruto = chamar(msgs, cfg, meta)
        try:
            obj = modelo_pydantic.model_validate_json(extrair_json(bruto))
            if validar:
                validar(obj)
            return obj
        except (ValidationError, RegraViolada) as e:
            erro = str(e)[:600]
        if reparo:
            if ultimo_recurso:
                try:
                    obj = modelo_pydantic.model_validate(ultimo_recurso(json.loads(extrair_json(bruto))))
                    if validar:
                        validar(obj)
                    meta.falhas.append("corte_deterministico_aplicado")
                    return obj
                except (ValidationError, RegraViolada, ValueError, TypeError, AttributeError):
                    pass
            raise SaidaInvalida(erro)
        meta.reparos += 1
        msgs += [{"role": "assistant", "content": bruto},
                 {"role": "user", "content": f"Sua resposta foi rejeitada pela validacao: {erro}\n"
                                             "Corrija e devolva SOMENTE o JSON valido, sem texto extra."}]
