"""Gera evidencias/execucao_<data>.md com chamadas REAIS ao OpenRouter (requer OPENROUTER_API_KEY).

Uso (de dentro de Entregaveis/IA.Generativa):  python -m evidencias.gerar [--so-avisos]
--so-avisos: roda so os avisos e grava execucao_<data>_avisos.md (nao sobrescreve a execucao completa/bot).
Sem chave: sai com codigo 2 sem inventar nada. Se nenhuma resposta real do modelo foi obtida (tudo caiu em
template/fallback), sai com codigo 3 e NAO grava arquivo. A chave nunca e impressa nem gravada.
Throttle entre itens (modelos free: 20 req/min): ZONARI_THROTTLE_S (padrao 3.5 s).
"""
import os
import sys
import time
from datetime import date
from pathlib import Path

from zonari_ia import config
from zonari_ia.aviso import gerar_aviso
from zonari_ia.bot import Bot
from zonari_ia.llm import LLMAuthErro
from zonari_ia.schemas import Hexagono

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "evidencias"
PERGUNTAS = [
    "O que significa o erro endereco_nao_localizado e como resolvo?",
    "O que é a revisão reforçada no cadastro com comprovante?",
    "O círculo de proteção compartilha minha localização em tempo real?",
    "A IA publica o aviso do hexágono sozinha?",
    "Quem vai ganhar a Copa do Mundo?",  # fora do escopo
]


def _meta(m) -> str:
    return (f"modelo `{m.modelo or '-'}` | tentativas {m.tentativas} | reparos {m.reparos} | "
            f"latência {m.latencia_ms} ms | usage total_tokens {m.tokens or 'n/d'} | falhas: {', '.join(m.falhas) or 'nenhuma'}")


def main(argv: list[str] | None = None) -> int:
    so_avisos = "--so-avisos" in (sys.argv[1:] if argv is None else argv)
    cfg = config.carregar()
    pausa = float(os.environ.get("ZONARI_THROTTLE_S", "3.5"))
    reqs, reais, ultimo = 0, 0, [0.0]

    def throttle() -> None:  # respeita o limite de taxa dos modelos free
        espera = pausa - (time.monotonic() - ultimo[0])
        if ultimo[0] and espera > 0:
            time.sleep(espera)

    def fim(m, real: bool) -> None:
        nonlocal reqs, reais
        reqs += m.tentativas
        reais += real
        ultimo[0] = time.monotonic()

    if not cfg.chave:
        print("OPENROUTER_API_KEY ausente: evidência real pendente. Defina a variável ou crie .env (veja .env.example).")
        return 2
    hoje = date.today().isoformat()
    L = [f"# Evidência de execução real ({hoje})", "",
         f"Modelos configurados (ordem de fallback): {', '.join(f'`{m}`' for m in cfg.modelos)}. "
         f"Temperatura {cfg.temperatura}, max_tokens {cfg.max_tokens}, response_format json_object: {'sim' if cfg.json_mode else 'não'}.",
         "Dados de entrada fictícios (`dados/`). Chamadas reais; nada nesta página foi editado à mão.", "",
         "## 1. Aviso do hexágono", ""]
    for arq in sorted((RAIZ / "dados").glob("hexagono_exemplo_*.json")):
        h = Hexagono.model_validate_json(arq.read_text(encoding="utf-8"))
        L += [f"### `{arq.name}` ({h.nome_referencia})", ""]
        throttle()
        try:
            r = gerar_aviso(h, cfg)
        except LLMAuthErro as e:
            print(f"ERRO: {e}")
            return 1
        except Exception as e:  # registra a falha controlada em vez de abortar a evidencia
            L += [f"Falha: `{type(e).__name__}: {e}`", ""]
            ultimo[0] = time.monotonic()
            continue
        fim(r.meta, r.origem == "modelo")
        L += [f"Entrada: {len(h.relatos)} relatos, {h.bos.total_30d} BOs (30 dias). Anonimização aplicada: `{r.anonimizacao or 'nada a remover'}`.",
              f"Origem: **{r.origem}** | publicável: **{r.publicavel}**", "", "```json",
              r.aviso.model_dump_json(indent=2), "```", "", _meta(r.meta), ""]
    L += ["## 2. Bot de ajuda", ""] if not so_avisos else []
    bot = Bot(cfg)
    for p in [] if so_avisos else PERGUNTAS:
        throttle()
        try:
            resp, m = bot.perguntar(p)
        except LLMAuthErro as e:
            print(f"ERRO: {e}")
            return 1
        except Exception as e:
            L += [f"### {p}", "", f"Falha: `{type(e).__name__}: {e}`", ""]
            ultimo[0] = time.monotonic()
            continue
        fim(m, bool(m.modelo))
        L += [f"### {p}", "", "```json", resp.model_dump_json(indent=2), "```", "", _meta(m), ""]
    print(f"Requisições HTTP feitas: {reqs} | respostas reais do modelo: {reais}")
    if not reais:
        print("ERRO: nenhuma resposta real do modelo (tudo caiu em fallback/template ou falhou). Evidência NÃO gravada.")
        return 3
    saida = SAIDA / f"execucao_{hoje}{'_avisos' if so_avisos else ''}.md"
    saida.write_text("\n".join(L), encoding="utf-8")
    print(f"Salvo em {saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
