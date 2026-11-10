"""CLI: python -m zonari_ia {aviso,chat,pergunta,modelos} (rodar de dentro de Entregaveis/IA.Generativa)."""
import argparse
import json
import sys
from pathlib import Path

import requests

from . import catalogo, config
from .aviso import gerar_aviso
from .bot import Bot
from .llm import LLMErro
from .schemas import Hexagono


def _meta(m) -> str:
    return f"modelo={m.modelo or '-'} tentativas={m.tentativas} reparos={m.reparos} latencia_ms={m.latencia_ms} tokens={m.tokens}"


def _mostrar_resposta(r, m) -> None:
    print(f"\n{r.resposta}\n  fontes: {', '.join(r.fontes) or '-'} | confianca: {r.confianca} | fora_do_escopo: {r.fora_do_escopo}")
    print(f"  [{_meta(m)}]")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="zonari_ia", description="IA generativa do Zonari")
    p.add_argument("--modelo", help="ID(s) do modelo, separados por virgula (substitui ZONARI_LLM_MODELOS)")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("aviso", help="gera o aviso de um hexagono")
    a.add_argument("--arquivo", required=True)
    sub.add_parser("chat", help="chat de ajuda no terminal")
    q = sub.add_parser("pergunta", help="uma pergunta ao bot (nao interativo)")
    q.add_argument("texto")
    sub.add_parser("modelos", help="lista modelos gratuitos do catalogo")
    args = p.parse_args(argv)
    try:
        if args.cmd == "modelos":
            catalogo.imprimir()
            return 0
        cfg = config.carregar(args.modelo)
        if args.cmd == "aviso":
            h = Hexagono.model_validate_json(Path(args.arquivo).read_text(encoding="utf-8"))
            res = gerar_aviso(h, cfg)
            print(res.aviso.model_dump_json(indent=2))
            print(f"origem={res.origem} publicavel={res.publicavel} anonimizacao={json.dumps(res.anonimizacao)}")
            print(f"[{_meta(res.meta)}]")
        elif args.cmd == "pergunta":
            _mostrar_resposta(*Bot(cfg).perguntar(args.texto))
        else:
            bot = Bot(cfg)
            print("Ajuda do Zonari. Digite sua dúvida ('sair' para encerrar).")
            while True:
                try:
                    txt = input("\nvocê> ").strip()
                except EOFError:
                    break
                if txt.lower() in ("sair", "exit"):
                    break
                if txt:
                    _mostrar_resposta(*bot.perguntar(txt))
    except (LLMErro, requests.RequestException) as e:
        print(f"Erro: {type(e).__name__ if isinstance(e, requests.RequestException) else 'LLM'}: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
