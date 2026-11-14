"""Gera relatorio/relatorio.pdf (fpdf2) a partir de modelo.md.
Uso, em Entregaveis/RPA:  python relatorio/gerar.py
Embute prints de relatorio/prints/ (os que faltarem viram aviso vermelho "PRINT PENDENTE") e o link de video/link.txt (se faltar: aviso).
Marcadores do modelo: ![legenda](caminho) imagem na largura da pagina; !![legenda](caminho) imagem em pagina paisagem;
{{tab:arquivo.md:N}} N-esima tabela de um md em analise/; {{resumo}} resumo_execucao.txt; {{link_video}}."""
import os
import re
from pathlib import Path

from fpdf import FPDF

RAIZ = Path(__file__).resolve().parent.parent
REL = RAIZ / "relatorio"
# ---- Identificação do trabalho: ÚNICO lugar a editar (capa e rodapé do PDF) ----
TITULO = "Zonari: Triagem de Relatos com RPA (UiPath)"
SUBTITULO = "CitizenTech: Da Análise de Processos à Automação com UiPath"
NOME = "Gustavo Bezerra Assumção"
RM = "RM 553076"
DISCIPLINA = "Robotic Process Automation"
PROFESSOR = "Cibele Lopes Ribeiro"
TURMA = "4ESPR"
PROJETO = "Zonari (Global Solution FIAP 2026 - CitizenTech)"
REPO_LINK = "https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/RPA"
DATA = "10/11/2026"
FONTES = [Path(os.environ.get("WINDIR", "/nonexistent")) / "Fonts", Path("/usr/share/fonts/truetype/dejavu"), Path("/usr/share/fonts/truetype/liberation")]
ARQ = {"": ["arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"],
       "B": ["arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
       "I": ["ariali.ttf", "DejaVuSans-Oblique.ttf", "LiberationSans-Italic.ttf"],
       "BI": ["arialbi.ttf", "DejaVuSans-BoldOblique.ttf", "LiberationSans-BoldItalic.ttf"],
       "M": ["cour.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf"]}


def _fonte(estilo):
    for nome in ARQ[estilo]:
        for d in FONTES:
            if (d / nome).exists():
                return str(d / nome)
    raise FileNotFoundError("fonte TrueType não encontrada (arial/dejavu/liberation)")


class Pdf(FPDF):
    land = False  # a última página é paisagem: o próximo conteúdo abre página retrato

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-12)
        self.set_font("A", "", 8)
        self.cell(0, 8, f"Zonari - RPA - {NOME} ({RM}) - pág. {self.page_no()}", align="C")


def capa(pdf: Pdf):
    pdf.add_page()
    pdf.set_y(55)
    pdf.set_font("A", "B", 24)
    pdf.multi_cell(0, 11, TITULO, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("A", "I", 13)
    pdf.multi_cell(0, 8, SUBTITULO, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)
    pdf.set_font("A", "", 13)
    for linha in (f"Disciplina: {DISCIPLINA}", f"Professora: {PROFESSOR}", PROJETO, "", f"{NOME} - {RM}", f"Turma {TURMA}", "",
                  "Repositório (pasta Entregaveis/RPA):", None, "", DATA):
        if linha is None:
            pdf.set_text_color(0, 0, 200)
            pdf.cell(0, 8, REPO_LINK, align="C", link=REPO_LINK, new_x="LMARGIN", new_y="NEXT")
            pdf.set_text_color(0, 0, 0)
        else:
            pdf.multi_cell(0, 8, linha, align="C", new_x="LMARGIN", new_y="NEXT")


def tabela(pdf: Pdf, tab: list[list[str]]):
    k = len(tab[0])
    est = len(tab) * (5.4 if k >= 5 else 7)  # tabela que cabe numa página não se parte
    if est < 150 and pdf.will_page_break(est):
        pdf.add_page()
    pdf.set_font("A", "", 7.6 if k >= 4 else 8.5)
    pesos = []
    for c in range(k):
        palavra = max(max((len(w) for w in lin[c].split()), default=1) for lin in tab)
        media = sum(len(lin[c]) for lin in tab[1:]) / max(1, len(tab) - 1)
        pesos.append(max(palavra * 1.6 + 2, min(media, 46)))
    with pdf.table(first_row_as_headings=True, line_height=4 if k >= 4 else 5, text_align="LEFT", col_widths=tuple(pesos),
                   padding=1) as t:
        for lin in tab:
            r = t.row()
            for c in lin:
                r.cell(c.replace("**", "").replace("`", ""))
    pdf.ln(3)


def _esc(s: str) -> str:
    """Sem crases; `--` e `__` são marcadores de markdown do fpdf2 e sumiriam do texto."""
    return s.replace("`", "").replace("--", "\\--").replace("__", "\\__")


def _paragrafo(pdf: Pdf, s: str):
    pdf.set_font("A", "", 9.5)
    if s.startswith("PENDENTE"):
        pdf.set_text_color(200, 0, 0)
    pdf.multi_cell(0, 5, _esc(s), markdown=True, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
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
    return len(tab) * (5.4 if len(tab[0]) >= 5 else 7) >= 150


def _imagem(pdf: Pdf, legenda: str, rel: str, paisagem: bool, juntar: bool):
    caminho = (REL / rel).resolve()
    if paisagem:
        pdf.add_page(orientation="L")
        pdf.land = True
    if caminho.exists():
        from PIL import Image
        w, h = Image.open(caminho).size
        alt = pdf.epw * h / w
        if alt > 150:  # print muito alto: limita pela altura
            alt = 150
        if not paisagem and pdf.will_page_break(alt + 10):
            pdf.add_page()
        pdf.image(str(caminho), w=min(pdf.epw, alt * w / h), h=alt if alt == 150 else 0)
    else:  # evidência que o aluno ainda não salvou: aviso visível, nunca silêncio
        if not paisagem and pdf.will_page_break(40):
            pdf.add_page()
        pdf.set_fill_color(255, 235, 235)
        pdf.set_draw_color(200, 0, 0)
        pdf.set_text_color(200, 0, 0)
        pdf.set_font("A", "B", 10)
        pdf.multi_cell(0, 14, f"PRINT PENDENTE: salvar em relatorio/prints/{Path(rel).name}", border=1, fill=True, align="C",
                       new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)
        pdf.set_draw_color(0, 0, 0)
    pdf.set_font("A", "I", 8)
    pdf.multi_cell(0, 4, legenda)
    pdf.ln(2)


def _bloco(pdf: Pdf, linhas: list[str], i: int, juntar: bool = True) -> int:
    """Renderiza o bloco que começa em `i` e devolve o índice da linha seguinte.
    `juntar`: títulos e parágrafos de introdução ficam na mesma página do que vem depois (tabela, parágrafo, imagem)."""
    s = linhas[i]
    if juntar and pdf.land and s.strip() and not s.startswith("!!"):
        pdf.add_page(orientation="P")
        pdf.land = False
    if s.startswith("```"):
        j = i + 1
        while not linhas[j].startswith("```"):
            j += 1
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
    if m := re.match(r"(!!?)\[(.*?)\]\((.*?)\)", s):
        _imagem(pdf, m.group(2), m.group(3), m.group(1) == "!!", juntar)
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


def _unidade(linhas: list[str], i: int) -> tuple[int, bool]:
    """Fim (exclusive) do que deve ficar colado ao título/parágrafo em `i`; e se termina antes de uma tabela comprida."""
    titulo, j = linhas[i].startswith("#"), _pular(linhas, i + 1)
    if j >= len(linhas):
        return i + 1, False
    seg = linhas[j]
    if seg.startswith("!!"):
        return i + 1, False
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
        return (i + 1, False) if titulo else _unidade(linhas, j)
    if seg.startswith("- "):
        return (j + 1 if titulo else i + 1), False
    if seg.startswith("```"):
        return i + 1, False
    return _unidade(linhas, j) if titulo else (i + 1, False)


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
            pdf.cell(0, 40)
    if teste.page_break_triggered:
        pdf.add_page()


def para_pdf(md: str, destino: Path):
    pdf = Pdf(format="A4")
    pdf.set_title(TITULO)
    pdf.set_author(NOME)
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(True, 16)
    for est in ("", "B", "I", "BI"):
        pdf.add_font("A", est, _fonte(est))
    pdf.add_font("M", "", _fonte("M"))
    capa(pdf)
    pdf.add_page()
    linhas, i = md.split("\n"), 0
    while i < len(linhas):
        i = _bloco(pdf, linhas, i)
    pdf.output(str(destino))


def _tab_md(arquivo: str, n: int) -> str:
    """N-ésima tabela (1-based) de um md em analise/."""
    linhas = (RAIZ / "analise" / arquivo).read_text(encoding="utf-8").split("\n")
    achadas, i = 0, 0
    while i < len(linhas):
        if linhas[i].startswith("|"):
            j = i
            while j < len(linhas) and linhas[j].startswith("|"):
                j += 1
            achadas += 1
            if achadas == n:
                return "\n".join(linhas[i:j])
            i = j
        else:
            i += 1
    raise ValueError(f"tabela {n} não encontrada em {arquivo}")


def _link_video() -> str:
    f = RAIZ / "video" / "link.txt"
    url = f.read_text(encoding="utf-8").strip() if f.exists() else ""
    if url.startswith("http"):
        return f"[{url}]({url})"
    return "PENDENTE: criar video/link.txt com o link do vídeo (até 3 min) e rodar este gerador de novo."


def main():
    md = (REL / "modelo.md").read_text(encoding="utf-8")
    md = re.sub(r"\{\{tab:(.+?):(\d+)\}\}", lambda m: _tab_md(m.group(1), int(m.group(2))), md)
    resumo = (RAIZ / "robo/referencia/esperado/resumo_execucao.txt").read_text(encoding="utf-8").strip()
    md = md.replace("{{resumo}}", resumo).replace("{{link_video}}", _link_video())
    para_pdf(md, REL / "relatorio.pdf")
    falta = [p for p in ("assessment", "studio_main", "studio_navegador", "execucao_portal", "planilha_resultado", "resumo_messagebox")
             if not (REL / "prints" / f"{p}.png").exists()]
    print("relatorio.pdf gerado" + (f" (prints pendentes: {', '.join(falta)})" if falta else ""))


if __name__ == "__main__":
    main()
