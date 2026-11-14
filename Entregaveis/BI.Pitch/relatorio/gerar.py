"""Gera relatorio.pdf (BI & Pitch) a partir dos .md de ../ e de ../../../README.md. Uso, em Entregaveis/BI.Pitch/relatorio:  python gerar.py
Links: MVP = 1ª URL azurewebsites do README; repositório = `git remote get-url origin`; vídeo = ../video/link.txt (ausente: aviso no console e no PDF)."""
import re
import subprocess
import sys
from pathlib import Path

import render
from render import Pdf, REL, _bloco, _esc, _fonte, link

RAIZ = REL.parents[2]
BASE = REL.parent
# ---- Identificação do trabalho: ÚNICO lugar a editar (capa e rodapé) ----
TITULO = "Zonari: negócio e pitch"
SUBTITULO = "Lean Canvas, modelo de negócio, indicadores de impacto e links do MVP"
NOME = "Gustavo Bezerra Assumção"
RM = "RM 553076"
DISCIPLINA = "Business Intelligence & Startup Development"
PROFESSOR = "Henio Luiz Scheidt"
TURMA = "4ESPR"
PROJETO = "Zonari (Global Solution FIAP 2026 - CitizenTech)"
DATA = "13/11/2026"
COR = {"VALIDADO": (200, 235, 205), "SUSTENTADA": (200, 235, 205), "PARCIAL": (255, 240, 195), "HIPÓTESE": (255, 225, 220)}


def _ler(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def links() -> list[tuple[str, str | None]]:
    mvp = re.search(r"https://\S+\.azurewebsites\.net", _ler(RAIZ / "README.md")).group(0)
    repo = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True, cwd=RAIZ).stdout.strip()
    repo = re.sub(r"\.git$", "", repo)
    arq = BASE / "video" / "link.txt"
    video = arq.read_text(encoding="utf-8").strip() if arq.exists() else ""
    if not video:
        print("AVISO: LINK DO VÍDEO PENDENTE (crie video/link.txt com a URL pública e rode de novo)", file=sys.stderr)
    return [("Vídeo-pitch:", video or None), ("MVP (URL pública):", mvp), ("Repositório:", repo), ("Ficha Técnica (README):", repo + "/blob/main/README.md")]


def linha_links(pdf: Pdf, ls):
    for rotulo, url in ls:
        pdf.set_font("A", "B", 11)
        pdf.cell(0, 7, rotulo, align="C", new_x="LMARGIN", new_y="NEXT")
        if url:
            pdf.set_font("A", "", 10.5)
            link(pdf, url, url, centro=True)
        else:
            pdf.set_font("A", "B", 10.5)
            pdf.set_text_color(200, 0, 0)
            pdf.cell(0, 6, "LINK DO VÍDEO PENDENTE", align="C", new_x="LMARGIN", new_y="NEXT")
            pdf.set_text_color(0, 0, 0)
        pdf.ln(2)


def capa(pdf: Pdf, ls):
    pdf.add_page()
    pdf.set_y(40)
    pdf.set_font("A", "B", 26)
    pdf.multi_cell(0, 12, TITULO, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("A", "I", 13)
    pdf.multi_cell(0, 8, SUBTITULO, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    pdf.set_font("A", "", 13)
    for t in (f"Disciplina: {DISCIPLINA}", f"Professor: {PROFESSOR}", PROJETO, "", f"{NOME} - {RM}", f"Turma {TURMA}", ""):
        pdf.multi_cell(0, 8, t, align="C", new_x="LMARGIN", new_y="NEXT")
    linha_links(pdf, ls)
    pdf.ln(2)
    pdf.cell(0, 8, DATA, align="C")


def tabela_md(linhas: list[str]) -> list[list[str]]:
    return [[c.strip() for c in l.strip("|").split("|")] for l in linhas if l.startswith("|") and not re.fullmatch(r"\|[-| ]+\|", l)]


def caixa(pdf: Pdf, x, y, w, h, titulo, texto, status):
    pdf.set_fill_color(*COR[status])
    pdf.set_draw_color(90, 90, 90)
    pdf.rect(x, y, w, h, style="DF")
    pdf.set_xy(x + 1, y + 1)
    pdf.set_font("A", "B", 7.5)
    pdf.multi_cell(w - 2, 3.6, titulo, new_x="LMARGIN", new_y="NEXT")
    topo = pdf.get_y()
    for tam in (7, 6.5, 6, 5.5):  # reduz a fonte até caber; sobrou texto = aviso
        pdf.set_font("A", "", tam)
        if len(pdf.multi_cell(w - 2, tam * 0.5, texto, dry_run=True, output="LINES")) * tam * 0.5 <= y + h - topo - 5:
            break
    else:
        print(f"AVISO: texto do bloco '{titulo}' não cabe na grade", file=sys.stderr)
    pdf.set_xy(x + 1, topo)
    pdf.multi_cell(w - 2, tam * 0.5, texto, new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(x + 1, y + h - 4.5)
    pdf.set_font("A", "B", 6.5)
    pdf.cell(w - 2, 4, status, new_x="LMARGIN", new_y="NEXT")


def grade(pdf: Pdf, tab):
    """Grade clássica do Lean Canvas: 5 colunas, 2 linhas altas + linha de custo/receita."""
    d = {l[0].split(". ", 1)[1]: (l[1], l[3].split(" (")[0]) for l in tab[1:]}
    x0, w, y0, hh = pdf.l_margin, pdf.epw / 5, pdf.get_y() + 1, 62
    pos = [("Problema", 0, 0, 2), ("Solução", 1, 0, 1), ("Métricas-chave", 1, 1, 1), ("Proposta de valor única", 2, 0, 2),
           ("Vantagem competitiva", 3, 0, 1), ("Canais", 3, 1, 1), ("Segmentos de cliente", 4, 0, 2)]
    for nome, c, r, span in pos:
        t, s = d[nome]
        caixa(pdf, x0 + c * w, y0 + r * hh / 2, w, hh / 2 * span, nome, t, s)
    for i, nome in enumerate(("Estrutura de custos", "Fontes de receita")):
        t, s = d[nome]
        caixa(pdf, x0 + i * w * 2.5, y0 + hh, w * 2.5, 28, nome, t, s)
    pdf.set_y(y0 + hh + 30)
    pdf.set_font("A", "I", 8)
    pdf.multi_cell(0, 4, "Verde: validado ou sustentado por persona e dado público. Amarelo: parcial (o detalhe diz o que falta). Vermelho: hipótese sem evidência.", new_x="LMARGIN", new_y="NEXT")


def md(pdf: Pdf, texto: str):
    linhas, i = texto.split("\n"), 0
    while i < len(linhas):
        i = _bloco(pdf, linhas, i)


def canvas(pdf: Pdf):
    linhas = _ler(BASE / "lean-canvas.md").split("\n")
    ini = next(i for i, l in enumerate(linhas) if l.startswith("|"))
    fim = next(i for i in range(ini, len(linhas)) if not linhas[i].startswith("|"))
    tab = tabela_md(linhas[ini:fim])
    md(pdf, "\n".join(l for l in linhas[:ini] if not l.startswith("Fonte única")).replace("# Lean Canvas consolidado", "# Lean Canvas"))
    md(pdf, "## Lean Canvas (visão em grade)")
    grade(pdf, tab)
    pdf.add_page()
    md(pdf, "## Detalhe por bloco")
    from render import tabela
    tabela(pdf, [[l[0], l[2], l[3], l[4]] for l in tab])
    md(pdf, "\n".join(linhas[fim:]))


def _secao(txt: str, ini: str, fim: str | None = None) -> list[str]:
    s = txt.split(ini, 1)[1]
    return (s.split(fim, 1)[0] if fim else s).strip().split("\n")


def _campo(sec: str, rot: str) -> str:
    return re.search(rf"\*\*{rot}:\*\* (.*)", sec).group(1)


def _paragrafo(pdf: Pdf, texto: str, fundo=(244, 244, 244), negrito=False):
    pdf.set_fill_color(*fundo)
    pdf.set_font("A", "B" if negrito else "", 9.5)
    pdf.multi_cell(0, 5, _esc(texto), fill=True, markdown=True, new_x="LMARGIN", new_y="NEXT")


def cartao(pdf: Pdf, sec: str):
    """Cartão de persona: perfil, frase, respostas 1, 3 e 7, objeção e disposição a pagar."""
    nome = sec.split("\n", 1)[0]
    resp = {m.group(1): m.group(0) for m in re.finditer(r"^(\d)\. .*$", sec.split("### Respostas", 1)[1].split("### Jornada")[0], re.M)}
    if pdf.will_page_break(95):
        pdf.add_page()
    pdf.set_text_color(255, 255, 255)
    _paragrafo(pdf, nome, fundo=(40, 60, 90), negrito=True)
    pdf.set_text_color(0, 0, 0)
    _paragrafo(pdf, "**Perfil:** " + _campo(sec, "Perfil") + " **Rotina:** " + _campo(sec, "Rotina e trajetos"))
    _paragrafo(pdf, "**Hoje usa:** " + _campo(sec, "Hoje usa"))
    _paragrafo(pdf, "**Em uma frase:** " + _campo(sec, "Frase-síntese"))
    for n in ("1", "3", "7"):
        _paragrafo(pdf, resp[n])
    _paragrafo(pdf, "**Objeção:** " + _campo(sec, "Objeção"), fundo=(255, 240, 215))
    _paragrafo(pdf, "**Disposição a pagar:** " + _campo(sec, "Disposição a pagar"), fundo=(255, 240, 215))
    pdf.ln(4)


def fontes(pdf: Pdf, linhas: list[str]):
    pdf.set_font("A", "", 9)
    for l in linhas:
        if m := re.match(r"- \[(.*?)\]\((https?://.*?)\)", l):
            pdf.set_text_color(0, 0, 200)
            pdf.write(4.8, m.group(1), link=m.group(2))
            pdf.set_text_color(0, 0, 0)
            pdf.ln(5.6)
        elif l.strip():
            md(pdf, l)


def validacao(pdf: Pdf):
    from render import tabela
    per = _ler(BASE / "validacao" / "personas.md")
    evi = _ler(BASE / "validacao" / "evidencias-publicas.md")
    pdf.add_page()
    md(pdf, "# Validação com personas")
    md(pdf, per.split("\n")[2])  # linha de método
    md(pdf, "## Personas")
    for sec in re.split(r"^## ", per, flags=re.M)[1:]:
        if not sec.startswith("Leitura cruzada"):
            cartao(pdf, sec)
    md(pdf, "## O que cada persona confirma ou refuta")
    md(pdf, "\n".join(_secao(per, "## Leitura cruzada")))
    md(pdf, "## Evidências públicas por hipótese")
    tab = tabela_md(_secao(evi, "## Hipótese, evidência e o que ela sustenta", "## Evidências internas"))
    tabela(pdf, [l[:3] for l in tab])
    if pdf.will_page_break(80):
        pdf.add_page()
    md(pdf, "## Status das hipóteses")
    tabela(pdf, [["Hipótese", "Status"]] + [[l[0], l[3]] for l in tab[1:]])
    md(pdf, "## Evidências internas (pipeline de Dados)")
    md(pdf, "\n".join(_secao(evi, "## Evidências internas (pipeline de Dados)", "## Fontes")))
    md(pdf, "## Fontes")
    fontes(pdf, _secao(evi, "## Fontes"))
    res = _ler(BASE / "validacao" / "resultados.md")
    if any(m.group(1).strip() for m in re.finditer(r"^- Perfil .*\):(.*)$", res, re.M)):  # opcional: só com ficha preenchida
        md(pdf, "## Entrevistas de campo")
        md(pdf, "\n".join(res.split("\n")[3:]))


def ficha(pdf: Pdf):
    r = _ler(RAIZ / "README.md")
    sec = r.split("## 1. Ficha Técnica do MVP")[1].split("\n## 2.")[0]
    pdf.add_page()
    md(pdf, "# Ficha Técnica do MVP")
    md(pdf, sec)


def main():
    render.RODAPE = f"Zonari - BI & Pitch - {NOME} ({RM})"
    ls = links()
    pdf = Pdf(format="A4")
    pdf.set_title(TITULO)
    pdf.set_author(NOME)
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(True, 16)
    for est in ("", "B", "I", "BI"):
        pdf.add_font("A", est, _fonte(est))
    capa(pdf, ls)
    pdf.add_page()
    canvas(pdf)
    pdf.add_page()
    md(pdf, _ler(BASE / "modelo-de-negocio.md"))
    pdf.add_page()
    md(pdf, _ler(BASE / "indicadores.md"))
    validacao(pdf)
    ficha(pdf)
    pdf.output(str(REL / "relatorio.pdf"))
    print(f"relatorio.pdf gerado ({pdf.page_no()} páginas)")


if __name__ == "__main__":
    main()
