"""Gera relatorio/relatorio.pdf (fpdf2) a partir de modelo.md + evidencias/ + docs/ + qualidade.json (variáveis em variaveis.py).
Uso, em Entregaveis/Dados:  python relatorio/gerar.py   (rode antes relatorio/dicionario.py, diagrama.py e consulta_png.py)"""
import os
import re
import sys
from pathlib import Path

from fpdf import FPDF

RAIZ = Path(__file__).resolve().parent.parent
REL = RAIZ / "relatorio"
sys.path.insert(0, str(REL))
from variaveis import variaveis  # noqa: E402

# ---- Identificação do trabalho: ÚNICO lugar a editar (capa e rodapé do PDF) ----
TITULO = "Zonari: Pipeline de Dados do MVP CitizenTech"
NOME = "Gustavo Bezerra Assumção"
RM = "RM 553076"
DISCIPLINA = "Big Data Architecture & Data Integration"
PROFESSOR = "Ana Machado"
TURMA = "4ESPR"
PROJETO = "Zonari (Global Solution FIAP 2026 - CitizenTech)"
REPO_URL = "https://github.com/Gustavo-b017/GS.26.Zonari"
REPO_PASTA = "Entregaveis/Dados"
REPO_LINK = f"{REPO_URL}/tree/main/{REPO_PASTA}"  # link clicável na capa
FONTES = [Path(os.environ.get("WINDIR", "/nonexistent")) / "Fonts", Path("/usr/share/fonts/truetype/dejavu"), Path("/usr/share/fonts/truetype/liberation")]
ARQ = {"": ["arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"],
       "B": ["arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
       "I": ["ariali.ttf", "DejaVuSans-Oblique.ttf", "LiberationSans-Italic.ttf"],
       "BI": ["arialbi.ttf", "DejaVuSans-BoldOblique.ttf", "LiberationSans-BoldItalic.ttf"],
       "M": ["cour.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf"]}


MANTER_MM = 90  # tabela mais baixa que isso não se parte entre páginas; mais alta parte-se (cabeçalho repete)
ALTURA_IMG = 225  # altura máxima de um print de celular, em mm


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
        self.cell(0, 8, f"Zonari - Dados - {NOME} ({RM}) - pág. {self.page_no()}", align="C")


def capa(pdf: Pdf, data: str):
    pdf.add_page()
    pdf.set_y(60)
    pdf.set_font("A", "B", 24)
    pdf.multi_cell(0, 11, TITULO, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)
    pdf.set_font("A", "", 13)
    for linha in (f"Disciplina: {DISCIPLINA}", f"Professora: {PROFESSOR}", PROJETO, "", f"{NOME} - {RM}", f"Turma {TURMA}", "",
                  "Repositório (pasta Entregaveis/Dados):", None, "", data):
        if linha is None:
            pdf.set_text_color(0, 0, 200)
            pdf.cell(0, 8, REPO_LINK, align="C", link=REPO_LINK, new_x="LMARGIN", new_y="NEXT")
            pdf.set_text_color(0, 0, 0)
        else:
            pdf.multi_cell(0, 8, linha, align="C", new_x="LMARGIN", new_y="NEXT")


def tabela(pdf: Pdf, tab: list[list[str]]):
    k = len(tab[0])
    est = len(tab) * (5.4 if k >= 5 else 7)  # tabela que cabe numa página não se parte
    if est < MANTER_MM and pdf.will_page_break(est):
        pdf.add_page()
    pdf.set_font("A", "", 6.8 if k >= 5 else 8.5)
    pesos = []
    for c in range(k):
        palavra = max(max((len(w) for w in lin[c].split()), default=1) for lin in tab)
        media = sum(len(lin[c]) for lin in tab[1:]) / max(1, len(tab) - 1)
        pesos.append(max(palavra * 1.6 + 2, min(media, 46)))
    with pdf.table(first_row_as_headings=True, line_height=3.6 if k >= 5 else 5, text_align="LEFT", col_widths=tuple(pesos),
                   padding=0.8 if k >= 5 else 1.2) as t:
        for lin in tab:
            r = t.row()
            for c in lin:
                r.cell(c.replace("**", "").replace("`", ""))
    pdf.ln(3)


def _esc(s: str) -> str:
    """Sem crases; `--` e `__` são marcadores de markdown do fpdf2 (sublinhado, itálico) e sumiriam do texto (ex.: `aviso --arquivo`)."""
    return s.replace("`", "").replace("--", "\\--").replace("__", "\\__")


def _paragrafo(pdf: Pdf, s: str):
    pdf.set_font("A", "", 9.5)
    pdf.multi_cell(0, 5, _esc(s), markdown=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1.5)


def _tab_em(linhas: list[str], i: int) -> list[list[str]]:
    tab = []
    while i < len(linhas) and linhas[i].startswith("|"):
        if not re.fullmatch(r"\|[-| ]+\|", linhas[i]):
            tab.append([c.strip() for c in linhas[i].strip("|").split("|")])
        i += 1
    return tab


def _pular(linhas, j):
    while j < len(linhas) and not linhas[j].strip():
        j += 1
    return j


def _comprida(tab: list[list[str]]) -> bool:
    return len(tab) * (5.4 if len(tab[0]) >= 5 else 7) >= MANTER_MM  # não cabe numa página: parte-se de qualquer jeito


def _par(pdf: Pdf, a, b):
    """Dois prints lado a lado, mesma altura, cada um com a própria legenda."""
    from PIL import Image
    ims = []
    for m in (a, b):
        c = (REL / m.group(2)).resolve()
        w, h = Image.open(c).size
        ims.append((c, w / h, m.group(1)))
    gap = 6
    alt = min(ALTURA_IMG - 40, (pdf.epw - gap) / sum(r for _, r, _ in ims))
    pdf.set_font("A", "I", 8)
    cap_h = 4 * max(len(pdf.multi_cell(alt * r, 4, leg, dry_run=True, output="LINES")) for _, r, leg in ims)
    if pdf.will_page_break(alt + cap_h + 4):
        pdf.add_page()
    x, y = pdf.l_margin, pdf.get_y()
    for c, r, leg in ims:
        pdf.image(str(c), x=x, y=y, w=alt * r)
        pdf.set_xy(x, y + alt + 1)
        pdf.multi_cell(alt * r, 4, leg)
        x += alt * r + gap
    pdf.set_xy(pdf.l_margin, y + alt + cap_h + 3)


def _bloco(pdf: Pdf, linhas: list[str], i: int, juntar: bool = True) -> int:
    """Renderiza o bloco que começa em `i` e devolve o índice da linha seguinte.
    `juntar`: títulos e parágrafos de introdução ficam na mesma página do que vem depois (tabela, parágrafo, imagem)."""
    s = linhas[i]
    if s.startswith("```"):
        j = i + 1
        while not linhas[j].startswith("```"):
            j += 1
        if pdf.will_page_break(4 * (j - i) + 4):
            pdf.add_page()  # bloco de código não se parte
        pdf.set_font("M", "", 8)
        pdf.set_fill_color(240, 242, 245)
        pdf.multi_cell(0, 4, "\n".join(linhas[i + 1:j]), fill=True)
        pdf.ln(2)
        return j + 1
    if s.startswith("|"):
        tab = _tab_em(linhas, i)
        while i < len(linhas) and linhas[i].startswith("|"):
            i += 1
        tabela(pdf, tab)
        return i
    if (m := re.match(r"!\[(.*?)\]\((.*?)\)", s)) and i + 1 < len(linhas) and (m2 := re.match(r"!\[(.*?)\]\((.*?)\)", linhas[i + 1])):
        _par(pdf, m, m2)  # dois prints em linhas seguidas ficam lado a lado
        return i + 2
    if m := re.match(r"!\[(.*?)\]\((.*?)\)", s):
        caminho = (REL / m.group(2)).resolve()
        if caminho.exists():
            from PIL import Image
            w, h = Image.open(caminho).size
            lw = min(pdf.epw, ALTURA_IMG * w / h)  # print de celular é alto: limita a altura
            if pdf.will_page_break(lw * h / w + 10):
                pdf.add_page()
            pdf.image(str(caminho), w=lw)
            pdf.set_font("A", "I", 8)
            pdf.multi_cell(0, 4, m.group(1)); pdf.ln(2)
        return i + 1
    if s.startswith("#"):
        if juntar:
            _juntar(pdf, linhas, i)
        nivel = len(s) - len(s.lstrip("#"))
        pdf.set_font("A", "B", {1: 18, 2: 14, 3: 11}[nivel])
        pdf.ln(3 if nivel > 1 else 0)
        pdf.multi_cell(0, 7 if nivel < 3 else 6, s.lstrip("# ").strip().replace("`", ""), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
        return i + 1
    if m := re.fullmatch(r"\[(.*?)\]\((https?://.*?)\)", s.strip()):  # link clicável
        pdf.set_font("A", "", 9.5)
        pdf.set_text_color(0, 0, 200)
        pdf.cell(0, 5, m.group(1), link=m.group(2), new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)
        pdf.ln(1.5)
        return i + 1
    if s.startswith("- "):
        pdf.set_font("A", "", 9.5)
        pdf.set_x(pdf.l_margin + 4)
        pdf.multi_cell(0, 5, "•  " + _esc(s[2:]), markdown=True, new_x="LMARGIN", new_y="NEXT")
        return i + 1
    if s.strip():
        if juntar:
            _juntar(pdf, linhas, i)
        _paragrafo(pdf, s)
    return i + 1


def _unidade(linhas: list[str], i: int, salto: int = 0) -> tuple[int, bool]:
    """Fim (exclusive) do que deve ficar colado ao título/parágrafo em `i`; e se termina antes de uma tabela comprida."""
    titulo, j = linhas[i].startswith("#"), _pular(linhas, i + 1)
    if j >= len(linhas):
        return i + 1, False
    seg = linhas[j]
    if seg.startswith("|"):
        tab = _tab_em(linhas, j)
        if _comprida(tab):
            return j, True
        fim = j
        while fim < len(linhas) and linhas[fim].startswith("|"):
            fim += 1
        return fim, False
    if seg.startswith("!["):
        return j + 1, False
    if seg.startswith("#"):
        return (i + 1, False) if titulo or salto >= 1 else _unidade(linhas, j, salto + 1)  # parágrafo cola no título seguinte, 1 salto só
    if seg.startswith("- "):
        return (j + 1 if titulo else i + 1), False
    if seg.startswith("```"):
        return i + 1, False
    return _unidade(linhas, j, salto) if titulo else (i + 1, False)  # título + parágrafo: segue a cadeia do parágrafo


def _juntar(pdf: Pdf, linhas: list[str], i: int):
    """Mede (sem desenhar) o título/parágrafo em `i` + o que vem colado depois; se quebraria a página, quebra antes."""
    fim, longa = _unidade(linhas, i)
    if fim <= i + 1 and not longa:
        return
    with pdf.offset_rendering() as teste:
        k = i
        while k < fim:
            k = _bloco(pdf, linhas, k, juntar=False)
        if longa:
            pdf.cell(0, 40)  # tabela comprida: precisa de espaço para ao menos as primeiras linhas
    if teste.page_break_triggered:
        pdf.add_page()


def para_pdf(md: str, destino: Path, data: str):
    pdf = Pdf(format="A4")
    pdf.set_title(TITULO)
    pdf.set_author(NOME)
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(True, 16)
    for est in ("", "B", "I", "BI"):
        pdf.add_font("A", est, _fonte(est))
    pdf.add_font("M", "", _fonte("M"))
    capa(pdf, data)
    pdf.add_page()
    linhas, i = md.split("\n"), 0
    while i < len(linhas):
        i = _bloco(pdf, linhas, i)
    pdf.output(str(destino))


def main():
    modelo = (REL / "modelo.md").read_text(encoding="utf-8")
    v = variaveis()
    md = re.sub(r"\{\{(\w+)\}\}", lambda m: str(v[m.group(1)]), modelo)
    para_pdf(md, REL / "relatorio.pdf", v["data_br"])
    print("relatorio.pdf gerado")


if __name__ == "__main__":
    main()
