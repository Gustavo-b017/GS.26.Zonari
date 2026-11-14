"""Gera prints (PNG) reais da CLI: roda cada comando, captura a saida exata e fotografa um terminal PowerShell em viewport mobile (390px, full page).

Exige playwright instalado no venv (`pip install playwright`); nao e dependencia do projeto.
Rodar de dentro da pasta IA.Generativa: `.venv/Scripts/python -m evidencias.prints`.
"""
import html
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "evidencias" / "prints"
PROMPT = r"PS Zonari\Entregaveis\IA.Generativa>"  # prompt ilustrativo, sem caminho da máquina
CHAT_IN = ["o circulo de protecao mostra minha localizacao?", "qual a capital da franca?", "sair"]
REDE = {"03_aviso_moderado", "04_aviso_anonimizacao", "05_pergunta", "06_chat"}
AVISO_2 = ["-m", "zonari_ia", "aviso", "--arquivo", "dados/hexagono_exemplo_2.json"]

# nome, args, comando exibido, stdin, env extra, corte (ultimas N linhas)
CENARIOS = [
    ("01_testes", ["-m", "pytest", "-v"], "python -m pytest -v | Select-Object -Last 40", None, {}, 40),
    ("02_modelos", ["-m", "zonari_ia", "modelos"], "python -m zonari_ia modelos", None, {}, None),
    ("03_aviso_moderado", AVISO_2, "python -m zonari_ia aviso --arquivo dados/hexagono_exemplo_2.json", None, {}, None),
    ("04_aviso_anonimizacao", ["-m", "zonari_ia", "aviso", "--arquivo", "dados/hexagono_exemplo_3.json"],
     "python -m zonari_ia aviso --arquivo dados/hexagono_exemplo_3.json", None, {}, None),
    ("05_pergunta", ["-m", "zonari_ia", "pergunta", "O que significa endereco_nao_localizado?"],
     'python -m zonari_ia pergunta "O que significa endereco_nao_localizado?"', None, {}, None),
    ("06_chat", ["-m", "zonari_ia", "chat"], "python -m zonari_ia chat", "\n".join(CHAT_IN) + "\n", {}, None),
    ("07_erro_sem_chave", AVISO_2,
     '$env:OPENROUTER_API_KEY=""; python -m zonari_ia aviso --arquivo dados/hexagono_exemplo_2.json',
     None, {"OPENROUTER_API_KEY": ""}, None),
]


def executar(args, stdin, env_extra, corte):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", **env_extra}
    r = subprocess.run([sys.executable, *args], cwd=RAIZ, env=env, input=stdin or "",
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding="utf-8", errors="replace", timeout=900)
    linhas = r.stdout.splitlines()
    return r.returncode, "\n".join(linhas[-corte:] if corte else linhas)


def precisa_repetir(texto, rc):
    return rc != 0 or "origem=fallback" in texto or "429" in texto


def inserir_digitado(texto, digitados):
    partes = texto.split("você> ")
    if len(partes) - 1 != len(digitados):
        raise SystemExit(f"prompts={len(partes) - 1} digitados={len(digitados)}")
    out = partes[0]
    for d, p in zip(digitados, partes[1:]):
        out += "você> " + html.escape(d) + p
    return out


def pagina(cmd, saida, quando):
    return f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<style>
body{{margin:0;background:#fff}}
#janela{{width:390px;box-sizing:border-box;background:#0c0c0c;overflow:hidden}}
#barra{{background:#1e1e1e;color:#cccccc;font:12px "Segoe UI",Arial,sans-serif;padding:8px 12px}}
pre{{margin:0;padding:10px 12px 6px;color:#cccccc;background:#0c0c0c;font:11px/1.35 "Cascadia Mono",Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere}}
#rodape{{color:#6b6b6b;font:10px Consolas,monospace;padding:0 12px 10px;background:#0c0c0c}}
</style></head><body>
<div id="janela"><div id="barra">Windows PowerShell</div>
<pre>{html.escape(PROMPT)} {html.escape(cmd)}
{html.escape(saida)}</pre>
<div id="rodape">Executado em {quando}</div></div></body></html>'''


def main():
    from playwright.sync_api import sync_playwright

    filtro = sys.argv[1:]  # opcional: nomes de cenarios para regerar so esses (ex.: 04_aviso_anonimizacao)
    cenarios = [c for c in CENARIOS if not filtro or c[0] in filtro]
    SAIDA.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="zonari_prints_"))  # HTML intermediario fora do repo
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        page = navegador.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        for i, (nome, args, cmd, stdin, env_extra, corte) in enumerate(cenarios):
            if i:
                time.sleep(4)
            limite = 3 if nome in REDE else 1
            for tentativa in range(1, limite + 1):
                rc, saida = executar(args, stdin, env_extra, corte)
                if tentativa == limite or not precisa_repetir(saida, rc):
                    break
                time.sleep(4)
            if "sk-or" in saida:
                raise SystemExit(f"{nome}: chave vazou na saida, abortado")
            origem = re.search(r"origem=\w+", saida)
            print(f"{nome}: rc={rc} tentativas={tentativa} {origem.group(0) if origem else ''}")
            if stdin:
                saida = inserir_digitado(saida, CHAT_IN)
            quando = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            arq = tmp / f"{nome}.html"
            arq.write_text(pagina(cmd, saida, quando), encoding="utf-8")
            page.goto(arq.as_uri())
            page.locator("#janela").screenshot(path=str(SAIDA / f"{nome}.png"))  # 390px de largura, altura do conteudo
        navegador.close()
    print(f"html intermediario: {tmp}")


if __name__ == "__main__":
    main()
