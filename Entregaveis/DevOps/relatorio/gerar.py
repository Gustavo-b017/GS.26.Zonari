"""Gera relatorio.pdf (fpdf2) a partir de modelo.md. Uso, em Entregaveis/DevOps/relatorio:  python diagrama.py && python gerar.py
Marcadores do modelo: ![legenda](caminho) imagem (caminho relativo a esta pasta; arquivo ausente vira aviso vermelho de pendência);
[texto](https://...) sozinho na linha vira link clicável; tabelas e listas em markdown simples; **negrito** em parágrafos."""
import os
import re
from pathlib import Path

from fpdf import FPDF

REL = Path(__file__).resolve().parent
# ---- Identificação do trabalho: ÚNICO lugar a editar (capa e rodapé do PDF) ----
TITULO = "Zonari: CitizenTech no Ar"
SUBTITULO = "MVP em produção no Azure, com CI/CD, segurança e monitoramento"
NOME = "Gustavo Bezerra Assumção"
RM = "RM 553076"
DISCIPLINA = "Secure DevOps Tools & Cloud Computing"
PROFESSOR = "Gabriel Henrique Boyczuk Arcanjo"
TURMA = "4ESPR"
PROJETO = "Zonari (Global Solution FIAP 2026 - CitizenTech)"
DATA = "14/11/2026"
MVP_LINK = "https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net"
REPO_URL = "https://github.com/Gustavo-b017/GS.26.Zonari"
LINKS = [("URL pública do MVP:", MVP_LINK), ("Repositório:", REPO_URL),
         ("Ficha Técnica (abre o README):", REPO_URL + "/blob/main/README.md")]
FONTES = [Path(os.environ.get("WINDIR", "/nonexistent")) / "Fonts", Path("/usr/share/fonts/truetype/dejavu"), Path("/usr/share/fonts/truetype/liberation")]
ARQ = {"": ["arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"],
       "B": ["arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
       "I": ["ariali.ttf", "DejaVuSans-Oblique.ttf", "LiberationSans-Italic.ttf"],
       "BI": ["arialbi.ttf", "DejaVuSans-BoldOblique.ttf", "LiberationSans-BoldItalic.ttf"]}
ALT_MAX = 105  # altura máxima (mm) de uma imagem
ALT_DIAGRAMA = 88  # diagrama da arquitetura: cabe na página da seção 2, sem deixar meia página em branco


def _fonte(estilo):
    for nome in ARQ[estilo]:
        for d in FONTES:
            if (d / nome).exists():
                return str(d / nome)
    raise FileNotFoundError("fonte TrueType não encontrada (arial/dejavu/liberation)")


class Pdf(FPDF):
    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-12)
        self.set_font("A", "", 8)
        self.cell(0, 8, f"Zonari - DevOps - {NOME} ({RM}) - pág. {self.page_no()}", align="C")


def _link(pdf: Pdf, texto: str, url: str, centro: bool = False):
    pdf.set_text_color(0, 0, 200)
    pdf.cell(0, 6, texto, align="C" if centro else "L", link=url, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)


def capa(pdf: Pdf):
    pdf.add_page()
    pdf.set_y(45)
    pdf.set_font("A", "B", 26)
    pdf.multi_cell(0, 12, TITULO, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("A", "I", 13)
    pdf.multi_cell(0, 8, SUBTITULO, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    pdf.set_font("A", "", 13)
    for linha in (f"Disciplina: {DISCIPLINA}", f"Professor: {PROFESSOR}", PROJETO, "", f"{NOME} - {RM}", f"Turma {TURMA}", ""):
        pdf.multi_cell(0, 8, linha, align="C", new_x="LMARGIN", new_y="NEXT")
    for rotulo, url in LINKS:
        pdf.set_font("A", "B", 11)
        pdf.cell(0, 7, rotulo, align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("A", "", 10.5)
        _link(pdf, url, url, centro=True)
        pdf.ln(2)
    pdf.ln(4)
    pdf.set_font("A", "", 13)
    pdf.cell(0, 8, DATA, align="C")


def tabela(pdf: Pdf, tab: list[list[str]]):
    k = len(tab[0])
    if pdf.will_page_break(len(tab) * 8):
        pdf.add_page()
    pdf.set_font("A", "", 8.5)
    pesos = []
    for c in range(k):
        palavra = max(max((len(w) for w in lin[c].split()), default=1) for lin in tab)
        media = sum(len(lin[c]) for lin in tab[1:]) / max(1, len(tab) - 1)
        pesos.append(max(palavra * 1.6 + 2, min(media, 46)))
    with pdf.table(first_row_as_headings=True, line_height=4.6, text_align="LEFT", col_widths=tuple(pesos), padding=1) as t:
        for lin in tab:
            r = t.row()
            for c in lin:
                r.cell(c.replace("**", "").replace("`", ""))
    pdf.ln(3)


def _esc(s: str) -> str:
    """Sem crases; `--` e `__` são marcadores de markdown do fpdf2 e sumiriam do texto."""
    return s.replace("`", "").replace("--", "\\--").replace("__", "\\__")


def _imagem(pdf: Pdf, legenda: str, rel: str):
    caminho = (REL / rel).resolve()
    if caminho.exists():
        from PIL import Image
        w, h = Image.open(caminho).size
        alt = min(ALT_DIAGRAMA if "arquitetura" in rel else ALT_MAX, pdf.epw * h / w)
        larg = alt * w / h
        if pdf.will_page_break(alt + 12):
            pdf.add_page()
        pdf.image(str(caminho), x=(pdf.w - larg) / 2, w=larg, h=alt)
        pdf.ln(1)
    else:  # evidência ausente: aviso visível, nunca silêncio
        pdf.set_fill_color(255, 235, 235)
        pdf.set_draw_color(200, 0, 0)
        pdf.set_text_color(200, 0, 0)
        pdf.set_font("A", "B", 10)
        pdf.multi_cell(0, 14, f"PRINT PENDENTE: {rel}", border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)
        pdf.set_draw_color(0, 0, 0)
    pdf.set_font("A", "I", 8)
    pdf.multi_cell(0, 4, legenda, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)


def _bloco(pdf: Pdf, linhas: list[str], i: int) -> int:
    s = linhas[i]
    if s.startswith("|"):
        tab = []
        while i < len(linhas) and linhas[i].startswith("|"):
            if not re.fullmatch(r"\|[-| ]+\|", linhas[i]):
                tab.append([c.strip() for c in linhas[i].strip("|").split("|")])
            i += 1
        tabela(pdf, tab)
        return i
    if m := re.match(r"!\[(.*?)\]\((.*?)\)", s):
        _imagem(pdf, m.group(1), m.group(2))
    elif s.startswith("#"):
        nivel = len(s) - len(s.lstrip("#"))
        if pdf.will_page_break(100 if nivel == 1 else 45):  # título (seção + 1º bloco) não fica sozinho no fim da página
            pdf.add_page()
        pdf.set_font("A", "B", {1: 18, 2: 14, 3: 11}[nivel])
        pdf.ln(3 if nivel > 1 else 0)
        pdf.multi_cell(0, 7, s.lstrip("# ").strip(), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
    elif m := re.fullmatch(r"\[(.*?)\]\((https?://.*?)\)", s.strip()):
        pdf.set_font("A", "", 9.5)
        _link(pdf, m.group(1), m.group(2))
        pdf.ln(1)
    elif s.startswith("- "):
        pdf.set_font("A", "", 9.5)
        pdf.set_x(pdf.l_margin + 4)
        pdf.multi_cell(0, 5, "•  " + _esc(s[2:]), markdown=True, new_x="LMARGIN", new_y="NEXT")
    elif s.strip():
        pdf.set_font("A", "", 9.5)
        if s.startswith("PENDENTE"):
            pdf.set_text_color(200, 0, 0)
        pdf.multi_cell(0, 5, _esc(s), markdown=True, new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)
        pdf.ln(1.5)
    return i + 1


def main():
    pdf = Pdf(format="A4")
    pdf.set_title(TITULO)
    pdf.set_author(NOME)
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(True, 16)
    for est in ("", "B", "I", "BI"):
        pdf.add_font("A", est, _fonte(est))
    capa(pdf)
    pdf.add_page()
    linhas, i = (REL / "modelo.md").read_text(encoding="utf-8").split("\n"), 0
    while i < len(linhas):
        i = _bloco(pdf, linhas, i)
    pdf.output(str(REL / "relatorio.pdf"))
    print(f"relatorio.pdf gerado ({pdf.page_no()} páginas)")


if __name__ == "__main__":
    main()
