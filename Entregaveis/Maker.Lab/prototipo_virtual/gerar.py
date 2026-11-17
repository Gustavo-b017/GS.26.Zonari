"""Gera prototipo_virtual.html (autossuficiente, abre por duplo clique): template + three.js vendorizado + GLB em base64 + texturas/simulação/app.
Uso (venv do cad):  cad/.venv/Scripts/python prototipo_virtual/gerar.py   [antes: cad/gerar.py gera maquete_colorida.glb]"""
import base64
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "cad"))
import maquete_cores as mc
import parametros as p

SAIDA = AQUI / "prototipo_virtual.html"
# Cópia hospedada no app (rota pública não listada; CSP própria em app/backend/zonari_api/main.py). Mudar o slug exige mudar lá também.
HOSPEDADA = AQUI.parents[2] / "app" / "frontend" / "public" / "v" / "maquete-6ebb00a0" / "index.html"


def dados():
    comps = [dict(id=i, nos=list(nos), cor=cor, existente=ex, nome=nome, funcao=fn) for i, nos, cor, ex, nome, fn in mc.COMPONENTES]
    return dict(glb=base64.b64encode((AQUI / mc.GLB).read_bytes()).decode(), componentes=comps, ponto=p.PONTO_NOME, linhas=[list(x) for x in p.LINHAS_PONTO])


def montar():
    ler = lambda *c: AQUI.joinpath(*c).read_text(encoding="utf-8")
    html = ler("src", "template.html")
    for chave, valor in (("{{DADOS}}", json.dumps(dados(), ensure_ascii=False)), ("{{VENDOR}}", ler("vendor", "three.bundle.js")),
                         ("{{SIM}}", ler("src", "sim.js")), ("{{TEXTURAS}}", ler("src", "texturas.js")), ("{{APP}}", ler("src", "app.js"))):
        assert chave in html, chave
        html = html.replace(chave, valor.replace("</script", "<\\/script"))
    SAIDA.write_text(html, encoding="utf-8")
    HOSPEDADA.parent.mkdir(parents=True, exist_ok=True)
    HOSPEDADA.write_text(html, encoding="utf-8")
    return SAIDA


if __name__ == "__main__":
    print(montar(), f"{SAIDA.stat().st_size // 1024} kB")
