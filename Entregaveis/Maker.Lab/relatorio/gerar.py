"""Gera relatorio.md (modelo.md + textos/ + fotos) e relatorio.pdf (fpdf2), no padrão de Dados e Visão.
Uso, dentro de Entregaveis/Maker.Lab/relatorio:  python gerar.py
Diretivas do modelo.md: `@incluir textos/x.md` (texto, sem o título), `@codigo caminho`, `@prancha laser|3d`,
`@arquivos` (lista de fabricacao/ com link). Imagem ausente vira quadro "FOTO PENDENTE".
Imagem `a|b|c`: a se existir, senão b e c lado a lado; `a+b+c`: sempre lado a lado."""
import os
import math
import re
import textwrap
from pathlib import Path

from fpdf import FPDF
from PIL import Image

import prancha

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent

# ---- Identificação do trabalho: ÚNICO lugar a editar (capa, rodapé e links) ----
NOME = "Gustavo Bezerra Assumção"
RM = "RM 553076"
DISCIPLINA = "Project-Based Maker Lab"
PROFESSOR = "Caio Rodrigues de Sousa"
TURMA = "4ESPR"
PROJETO = "Zonari (Global Solution FIAP 2026 - CitizenTech)"
TITULO = "Módulo solar para ponto de ônibus de bairro"
REPO_URL = "https://github.com/Gustavo-b017/GS.26.Zonari"
REPO_PASTA = f"{REPO_URL}/tree/main/Entregaveis/Maker.Lab"
MVP_URL = "https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net"
PROTO_URL = "https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net/v/maquete-6ebb00a0/"  # protótipo virtual hospedado, público, sem login
FONTES = [Path(os.environ.get("WINDIR", "/nonexistent")) / "Fonts", Path("/usr/share/fonts/truetype/dejavu"), Path("/usr/share/fonts/truetype/liberation")]
ARQ = {"": ["arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"],
       "B": ["arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"],
       "I": ["ariali.ttf", "DejaVuSans-Oblique.ttf", "LiberationSans-Italic.ttf"],
       "BI": ["arialbi.ttf", "DejaVuSans-BoldOblique.ttf", "LiberationSans-BoldItalic.ttf"],
       "M": ["cour.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf"]}
URL = re.compile(r"https?://[^\s)\]|]+")
MDLINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\(https?://[^)\s]+\)|https?://[^\s)\]|]+)")
PAGINAS: dict = {}  # número da seção -> página (preenchido na 1ª passada; alimenta {{pgN}})
H_MAX = 100  # altura máxima de imagem (mm)


def _fonte(estilo):
    for nome in ARQ[estilo]:
        for d in FONTES:
            if (d / nome).exists():
                return str(d / nome)
    raise FileNotFoundError("fonte TrueType não encontrada (arial/dejavu/liberation)")


def variaveis() -> dict:
    mw = AQUI.parent / "campo" / "makerworld_link.txt"
    link = mw.read_text(encoding="utf-8").strip() if mw.exists() else ""
    return dict(nome=NOME, rm=RM, disciplina=DISCIPLINA, professor=PROFESSOR, turma=TURMA, projeto=PROJETO,
                titulo=TITULO, repo_url=REPO_URL, repo_pasta=REPO_PASTA, mvp_url=MVP_URL, proto_url=PROTO_URL,
                makerworld_link=link if link.startswith("http") else "LINK PENDENTE")


def expandir(md: str) -> str:
    """Resolve diretivas @... e variáveis {{...}}."""
    v = variaveis()
    saida = []
    for lin in md.split("\n"):
        if m := re.match(r"@incluir (.+)", lin):
            corpo = (RAIZ / m.group(1).strip()).read_text(encoding="utf-8").split("\n")[1:]  # sem o título
            saida += [("#" + x) if x.startswith("#") else x for x in corpo]
        elif m := re.match(r"@codigo (.+)", lin):
            saida += ["```", (RAIZ / m.group(1).strip()).read_text(encoding="utf-8").strip(), "```"]
        elif m := re.match(r"@prancha (\w+)", lin):
            fn = prancha.laser if m.group(1) == "laser" else prancha.impressao
            png = AQUI / f"_prancha_{m.group(1)}.png"
            ok = fn(png)
            saida.append(f"![Prancha de peças ({m.group(1)})]({png.name})" if ok else "![Prancha de peças]()")
        elif lin.strip() == "@arquivos":
            saida.append(prancha.lista_arquivos(REPO_PASTA))
        elif lin.strip() == "@tabela_fab":
            saida.append(prancha.tabela_fab())
        else:
            saida.append(lin)
    txt = re.sub(r"\{\{pg(\d+)\}\}", lambda m: str(PAGINAS.get(m.group(1), "-")), "\n".join(saida))
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(v[m.group(1)]), txt)


class Pdf(FPDF):
    primeira_secao = True  # a 1ª seção usa a página que o sumário já abriu

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-12)
        self.set_font("A", "", 8)
        self.cell(0, 8, f"Zonari - Maker Lab - {NOME} ({RM}) - pág. {self.page_no()}", align="C")


def rico(pdf, texto, h=5, tam=9.5):
    """Escreve texto com **negrito**, `código` e links clicáveis (URL vira link azul)."""
    for parte in TOKEN.split(texto):
        if not parte:
            continue
        if parte.startswith("**"):
            pdf.set_font("A", "B", tam); pdf.write(h, parte[2:-2])
        elif parte.startswith("`"):
            pdf.set_font("M", "", tam - 1); pdf.write(h, parte[1:-1])
        elif MDLINK.fullmatch(parte):
            m = MDLINK.fullmatch(parte)
            pdf.set_font("A", "", tam); pdf.set_text_color(0, 0, 200)
            pdf.write(h, m.group(1), link=m.group(2)); pdf.set_text_color(0, 0, 0)
        elif parte.startswith("http"):
            url = parte.rstrip(".,;")
            pdf.set_font("A", "", tam); pdf.set_text_color(0, 0, 200)
            pdf.write(h, url, link=url); pdf.set_text_color(0, 0, 0)
            pdf.write(h, parte[len(url):])
        else:
            pdf.set_font("A", "", tam); pdf.write(h, parte)
    pdf.set_font("A", "", tam)


def pendente(pdf, descricao):
    h = 34
    if pdf.will_page_break(h + 6):
        pdf.add_page()
    y = pdf.get_y()
    pdf.set_draw_color(180, 60, 60); pdf.set_fill_color(252, 240, 240)
    pdf.rect(pdf.l_margin, y, pdf.epw, h, style="DF")
    pdf.set_xy(pdf.l_margin, y + h / 2 - 6)
    pdf.set_font("A", "B", 11); pdf.set_text_color(160, 40, 40)
    pdf.multi_cell(pdf.epw, 6, f"FOTO PENDENTE: {descricao}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0); pdf.set_draw_color(0, 0, 0)
    pdf.set_y(y + h + 4)


def imagem(pdf, legenda, caminho):
    """`a.jpg|b.png|c.png`: usa a.jpg se existir; senao mostra as demais lado a lado (prints do prototipo virtual); nenhuma existe -> FOTO PENDENTE."""
    if "+" in caminho:   # a+b+c: sempre lado a lado
        return linha_de_imagens(pdf, legenda, [(AQUI / c).resolve() for c in caminho.split("+")])
    primeiro, *alternativas = caminho.split("|")
    arq = (AQUI / primeiro).resolve()
    if not arq.is_file():
        alt = [a for a in ((AQUI / c).resolve() for c in alternativas) if a.is_file()]
        return linha_de_imagens(pdf, legenda, alt) if alt else pendente(pdf, legenda)
    w0, h0 = Image.open(arq).size
    w = min(pdf.epw, H_MAX * w0 / h0)
    h = w * h0 / w0
    livre = pdf.h - pdf.b_margin - pdf.get_y() - 10
    if h > livre:
        if livre >= 0.65 * h:  # cabe reduzida: evita página quase vazia
            w, h = w * livre / h, livre
        else:
            pdf.add_page()
    pdf.image(str(arq), x=pdf.l_margin + (pdf.epw - w) / 2, w=w)
    pdf.set_font("A", "I", 8)
    pdf.multi_cell(0, 4, legenda, new_x="LMARGIN", new_y="NEXT"); pdf.ln(2)


def linha_de_imagens(pdf, legenda, arqs, gap=3):
    """Imagens lado a lado, mesma altura, ocupando a largura util."""
    tam = [Image.open(a).size for a in arqs]
    h = (pdf.epw - gap * (len(arqs) - 1)) / sum(w / hh for w, hh in tam)
    if pdf.will_page_break(h + 12):
        pdf.add_page()
    x, y = pdf.l_margin, pdf.get_y()
    for a, (w0, h0) in zip(arqs, tam):
        w = h * w0 / h0
        pdf.image(str(a), x=x, y=y, w=w); x += w + gap
    pdf.set_y(y + h + 1)
    pdf.set_font("A", "I", 8)
    pdf.multi_cell(0, 4, legenda, new_x="LMARGIN", new_y="NEXT"); pdf.ln(2)


def tabela(pdf, tab):
    n = len(tab[0])
    tam = 7.5 if n > 4 else 8.5
    pdf.set_font("A", "", tam)
    limpa = [[MDLINK.sub(lambda m: m.group(1), c).replace("**", "").replace("`", "") for c in l] for l in tab]
    medias = [min(70, max(6, sum(len(l[k]) for l in limpa) / len(limpa))) for k in range(n)]
    minw = [min(30, max((pdf.get_string_width(w) for l in limpa for w in l[k].split()), default=8) + 3) for k in range(n)]
    larg = [m * pdf.epw / sum(medias) for m in medias]
    for _ in range(3):  # garante a maior palavra de cada coluna; o resto cede espaço
        fixo = [k for k in range(n) if larg[k] < minw[k]]
        for k in fixo:
            larg[k] = minw[k]
        livre = [k for k in range(n) if k not in fixo]
        if livre:
            f = (pdf.epw - sum(larg[k] for k in fixo)) / sum(larg[k] for k in livre)
            for k in livre:
                larg[k] *= f
    alt = sum(max(math.ceil(pdf.get_string_width(c) / (larg[k] - 2)) for k, c in enumerate(l)) * 4.4 + 1 for l in limpa)
    if alt < 110 and pdf.will_page_break(alt):  # tabela curta não se parte
        pdf.add_page()
    with pdf.table(first_row_as_headings=True, line_height=4.4, text_align="LEFT", col_widths=tuple(larg)) as t:
        for lin in tab:
            r = t.row()
            for c in lin:
                m, u = MDLINK.search(c), URL.search(c)
                link = m.group(2) if m else (u.group(0).rstrip(".,;") if u else None)
                r.cell(MDLINK.sub(lambda m: m.group(1), c).replace("**", "").replace("`", ""), link=link)
    pdf.ln(3)


def toc(pdf, outline):
    pdf.set_x(pdf.l_margin); pdf.set_font("A", "B", 16); pdf.cell(0, 10, "Sumário", new_x="LMARGIN", new_y="NEXT"); pdf.ln(2)
    pdf.set_font("A", "", 11)
    for s in outline:
        pdf.cell(pdf.epw - 14, 7, s.name, link=pdf.add_link(page=s.page_number))
        pdf.cell(14, 7, str(s.page_number), align="R", new_x="LMARGIN", new_y="NEXT")


def capa(pdf):
    pdf.add_page()
    pdf.ln(35)
    pdf.set_font("A", "B", 26); pdf.multi_cell(0, 12, TITULO, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("A", "", 13); pdf.ln(3)
    pdf.multi_cell(0, 7, "Antes e depois de um objeto da cidade: CAD, fabricação (impressão 3D) e publicação no MakerWorld", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(18)
    for lin in (f"Disciplina: {DISCIPLINA}", f"Professor: {PROFESSOR}", PROJETO, "", f"{NOME} - {RM}", f"Turma {TURMA}", "", "Entrega: 19/11/2026"):
        pdf.cell(0, 7, lin, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    v = variaveis()
    for rot, url in (("Pasta do repositório", v["repo_pasta"]), ("Protótipo virtual", PROTO_URL), ("App Zonari (MVP)", MVP_URL), ("MakerWorld", v["makerworld_link"])):
        pdf.set_font("A", "B", 10); pdf.cell(42, 7, rot + ":")
        pdf.set_font("A", "", 9)
        if url.startswith("http"):
            pdf.set_text_color(0, 0, 200); pdf.multi_cell(0, 7, url, link=url, new_x="LMARGIN", new_y="NEXT"); pdf.set_text_color(0, 0, 0)
        else:
            pdf.set_text_color(160, 40, 40); pdf.multi_cell(0, 7, url, new_x="LMARGIN", new_y="NEXT"); pdf.set_text_color(0, 0, 0)


def prox_visual(linhas, i):
    """True se o próximo bloco depois do título é tabela ou imagem (precisa de mais espaço)."""
    for x in linhas[i + 1:]:
        if x.strip():
            return x.startswith(("|", "!"))
    return False


def corpo(pdf, md):
    linhas, i = md.split("\n"), 0
    while i < len(linhas):
        s = linhas[i]
        if s.startswith("```"):
            i += 1; bloco = []
            while not linhas[i].startswith("```"):
                bloco.append(linhas[i]); i += 1
            pdf.set_font("M", "", 7); pdf.set_fill_color(240, 242, 245)
            quebradas = []
            for lb in bloco:  # quebra com recuo, sem cortar palavra
                ind = " " * (len(lb) - len(lb.lstrip()) + 4)
                quebradas += textwrap.wrap(lb, 105, subsequent_indent=ind, replace_whitespace=False, drop_whitespace=False) or [""]
            pdf.multi_cell(0, 3.6, "\n".join(quebradas), fill=True, new_x="LMARGIN", new_y="NEXT"); pdf.ln(2)
        elif s.startswith("|"):
            tab = []
            while i < len(linhas) and linhas[i].startswith("|"):
                if not re.fullmatch(r"\|[-| ]+\|", linhas[i]):
                    tab.append([c.strip() for c in linhas[i].strip("|").split("|")])
                i += 1
            i -= 1
            tabela(pdf, tab)
        elif m := re.match(r"!\[(.*?)\]\((.*?)\)", s):
            imagem(pdf, m.group(1), m.group(2))
        elif s.startswith("#"):
            n = len(s) - len(s.lstrip("#"))
            titulo = s.lstrip("# ").strip()
            if n == 1:
                i += 1
                continue  # o título já está na capa
            if n == 2:
                if not pdf.primeira_secao and pdf.will_page_break(80 if prox_visual(linhas, i) else 60):
                    pdf.add_page()
                pdf.primeira_secao = False
                pdf.start_section(titulo, level=0)
            elif pdf.will_page_break(80 if prox_visual(linhas, i) else 40):  # sem título órfão no fim da página
                pdf.add_page()
            pdf.set_font("A", "B", {1: 18, 2: 15, 3: 12, 4: 10.5}.get(n, 10.5))
            pdf.ln(3 if n > 2 else 0)
            pdf.multi_cell(0, 7, titulo, new_x="LMARGIN", new_y="NEXT"); pdf.ln(1)
        elif m := re.match(r"(- |\d+\. )(.*)", s):
            pdf.set_font("A", "", 9.5)
            marca = "•  " if m.group(1) == "- " else m.group(1) + " "
            pdf.set_left_margin(pdf.l_margin + 5); pdf.set_x(pdf.l_margin - 5)
            pdf.write(5, marca); rico(pdf, m.group(2)); pdf.ln(5.5)
            pdf.set_left_margin(pdf.l_margin - 5)
        elif s.strip():
            pdf.set_x(pdf.l_margin); rico(pdf, s); pdf.ln(6.5)
        i += 1


def montar(md_modelo):
    md = expandir(md_modelo)
    pdf = Pdf(format="A4")
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(True, 16)
    for est in ("", "B", "I", "BI"):
        pdf.add_font("A", est, _fonte(est))
    pdf.add_font("M", "", _fonte("M"))
    pdf.set_title(f"{TITULO} - Maker Lab"); pdf.set_author(NOME)
    capa(pdf)
    pdf.add_page()
    pdf.insert_toc_placeholder(toc, pages=1)
    corpo(pdf, md)
    return md, pdf


def main():
    modelo = (AQUI / "modelo.md").read_text(encoding="utf-8")
    _, pdf = montar(modelo)  # 1ª passada: descobre as páginas das seções
    PAGINAS.update({s.name.split(".")[0]: s.page_number for s in pdf._outline})
    md, pdf = montar(modelo)
    (AQUI / "relatorio.md").write_text(md, encoding="utf-8")
    pdf.output(str(AQUI / "relatorio.pdf"))
    print(f"relatorio.md e relatorio.pdf gerados ({pdf.page_no()} páginas)")


if __name__ == "__main__":
    main()
