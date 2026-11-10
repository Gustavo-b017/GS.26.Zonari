"""Gera relatorio/relatorio.md e relatorio.pdf (fpdf2) a partir de modelo.md + evidencias/ + docs/ + DuckDB (via docs).
Uso, em Entregaveis/Dados:  python relatorio/gerar.py   (rode antes relatorio/dicionario.py, diagrama.py e consulta_png.py)"""
import json
import re
from pathlib import Path

from fpdf import FPDF

RAIZ = Path(__file__).resolve().parent.parent
REL = RAIZ / "relatorio"

# ---- Identificação do trabalho: ÚNICO lugar a editar (capa e rodapé do PDF) ----
TITULO = "Zonari: Pipeline de Dados do MVP CitizenTech"
NOME = "Gustavo Bezerra Assumção"
RM = "RM 553076"
DISCIPLINA = "Big Data"
PROFESSOR = "Ana Machado"
TURMA = "4ESPR"
PROJETO = "Zonari (Global Solution FIAP 2026 - CitizenTech)"
REPO_URL = "https://github.com/Gustavo-b017/GS.26.Zonari"
REPO_PASTA = "Entregaveis/Dados"
DATA = "10/11/2026"
FONTES = [Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/dejavu"), Path("/usr/share/fonts/truetype/liberation")]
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


def n(x) -> str:
    return f"{x:,}".replace(",", ".")


def secao(md: str, titulo: str) -> list[str]:
    """Linhas de tabela markdown da seção cujo título contém `titulo`."""
    linhas, dentro, out = md.split("\n"), False, []
    for l in linhas:
        if l.startswith("#"):
            dentro = titulo in l
        elif dentro and l.startswith("|"):
            out.append(l)
    return out


def dicionario_md() -> str:
    """Camadas (arquivos docs/dicionario_<camada>.md) + regras do índice, com títulos no nível do relatório."""
    partes = []
    for c in ("raw", "bronze", "silver", "gold"):
        txt = (RAIZ / "docs" / f"dicionario_{c}.md").read_text(encoding="utf-8").split("\n")
        corpo = [l for l in txt if not l.startswith("# ") and not l.startswith("Voltar")]
        partes.append(f"**Camada {c}.** " + "\n".join(corpo).strip("\n"))
    idx = (RAIZ / "docs" / "dicionario_de_dados.md").read_text(encoding="utf-8")
    regras = idx[idx.index("## Flags de qualidade"):].replace("## ", "### ")
    return "\n\n".join(partes) + "\n\n" + regras


def resumo_tabelas(q: dict) -> str:
    sys_grao = {"raw.ssp_bo": "linha da planilha SSP (capital)", "raw.relatos": "relato do CSV", "raw.ingest_log": "arquivo x aba lida",
                "bronze.ssp_bo": "linha única tipada, com flags", "bronze.relatos": "relato único tipado",
                "silver.ssp_bo": "linha válida, sem coordenada, com H3", "silver.relatos": "relato válido, com H3",
                "gold.atencao_hexagono": "hexágono H3 res 9 (estado atual)", "gold.serie_mensal_hexagono": "hexágono x mês (linha do tempo)",
                "gold.atencao_trimestral_hexagono": "hexágono x trimestre (nível de atenção)"}
    l = ["| tabela | grão | linhas |", "|---|---|---|"]
    l += [f"| `{t}` | {sys_grao[t]} | {n(q['contagens'][t])} |" for t in sys_grao]
    return "\n".join(l)


def variaveis() -> dict:
    q = json.loads((RAIZ / "data" / "relatorios" / "qualidade.json").read_text(encoding="utf-8"))
    ex = (RAIZ / "evidencias" / "execucao_2026-11-10.md").read_text(encoding="utf-8")
    ssp = ex[ex.index("### Duração por task (ssp_todos_2)"):ex.index("### Linhas por arquivo")]
    tab = [l for l in ssp.split("\n") if l.startswith("|")]
    dur = {l.split("|")[1].strip(): l.split("|")[3].strip() for l in tab[2:]}
    run_s = re.search(r"run completo (\d+) s", ssp).group(1)
    ui = ssp  # duração do run vem do texto da evidência
    top = secao(ex, "Top 10 hexágonos (histórico")
    fl = q["flags_pct"]["bronze.ssp_bo"]
    desc, bronze = q["removidos"]["ssp_bo"]["descartados_silver"], q["contagens"]["bronze.ssp_bo"]
    arqs = sorted((RAIZ / "data" / "downloads").glob("SPDadosCriminais_*.xlsx"))
    niveis = str(q["niveis_atencao"]).replace("'", "")
    lidas = sum(r["linhas_lidas"] for r in q["raw_ingest_log"])
    anos = sorted({int(re.search(r"\d{4}", r["arquivo"]).group()) for r in q["raw_ingest_log"] if r["status"] == "ok"})
    testes = re.search(r"(\d+ passed in [\d.]+s)", (RAIZ / "evidencias" / "testes.txt").read_text(encoding="utf-8")).group(1)
    return {
        "xlsx_mb": round(sum(a.stat().st_size for a in arqs) / len(arqs) / 1e6) if arqs else "200",
        "anos": f"{anos[0]} a {anos[-1]}", "n_anos": len(anos), "linhas_lidas": n(lidas),
        "cobertura": f"{q['cobertura_silver']['min']} a {q['cobertura_silver']['max']}",
        "tabela_arquivos": "\n".join(secao(ex, "Linhas por arquivo")), "tabela_ano_fato": "\n".join(secao(ex, "Linhas por ano do fato")),
        "ram_pico": re.search(r"Pico de memória do container: ([\d,]+ GiB)", ex).group(1),
        "n_tasks": len(dur), "dur_gold": dur["gold"],
        "tabela_resumo": resumo_tabelas(q), "dicionario": dicionario_md(),
        "tabela_duracao": "\n".join(["| task | estado | duração (s) |", "|---|---|---|"] + tab[2:]),
        "duracao_nota": f"Run completo de {run_s} s (inclui a latência de agendamento entre tasks). `extrair` levou menos de 1 s porque os cinco xlsx já estavam no cache; `raw_ssp` domina porque lê dez abas de cerca de 600 mil linhas cada.",
        "dedup": q["removidos"]["ssp_bo"]["dedup_bronze"], "descartadas": n(desc), "pct_desc": f"{desc / bronze * 100:.1f}".replace(".", ","),
        "silver_bo": n(q["contagens"]["silver.ssp_bo"]),
        "tabela_flags": "\n".join(["| flag | % das linhas |", "|---|---|"] + [f"| `{k}` | {v}% |" for k, v in fl.items()]),
        "niveis": niveis, "tabela_top10": "\n".join(top), "testes": testes,
        "bo_distintos": n(int(re.search(r"distintos na bronze: ([\d.]+) BOs", (RAIZ / "docs" / "dicionario_de_dados.md").read_text(encoding="utf-8")).group(1).replace(".", ""))),
        "bo_linhas": n(bronze),
        "pct_hora": str(fl["flag_hora_ausente"]).replace(".", ","),
        "_ui": ui,
    }


class Pdf(FPDF):
    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-12)
        self.set_font("A", "", 8)
        self.cell(0, 8, f"Zonari - Dados - {NOME} ({RM}) - pág. {self.page_no()}", align="C")


def capa(pdf: Pdf):
    pdf.add_page()
    pdf.set_y(60)
    pdf.set_font("A", "B", 24)
    pdf.multi_cell(0, 11, TITULO, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)
    pdf.set_font("A", "", 13)
    for linha in (f"Disciplina: {DISCIPLINA}", f"Professora: {PROFESSOR}", PROJETO, "", f"{NOME} - {RM}", f"Turma {TURMA}", "",
                  f"Repositório: {REPO_URL}", f"(pasta {REPO_PASTA})", "", DATA):
        pdf.multi_cell(0, 8, linha, align="C", new_x="LMARGIN", new_y="NEXT")


def tabela(pdf: Pdf, tab: list[list[str]]):
    k = len(tab[0])
    est = len(tab) * (5.4 if k >= 5 else 7)  # tabela que cabe numa página não se parte
    if est < 150 and pdf.will_page_break(est):
        pdf.add_page()
    pdf.set_font("A", "", 6.8 if k >= 5 else 8.5)
    pesos = []
    for c in range(k):
        palavra = max(max((len(w) for w in lin[c].split()), default=1) for lin in tab)
        media = sum(len(lin[c]) for lin in tab[1:]) / max(1, len(tab) - 1)
        pesos.append(max(palavra + 2, min(media, 46)))
    with pdf.table(first_row_as_headings=True, line_height=3.6 if k >= 5 else 5, text_align="LEFT", col_widths=tuple(pesos),
                   padding=0.8 if k >= 5 else 1.2) as t:
        for lin in tab:
            r = t.row()
            for c in lin:
                r.cell(c.replace("**", "").replace("`", ""))
    pdf.ln(3)


def _paragrafo(pdf: Pdf, s: str):
    pdf.set_font("A", "", 9.5)
    pdf.multi_cell(0, 5, s.replace("`", ""), markdown=True, new_x="LMARGIN", new_y="NEXT")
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
    return len(tab) * (5.4 if len(tab[0]) >= 5 else 7) >= 150  # não cabe numa página: parte-se de qualquer jeito


def _bloco(pdf: Pdf, linhas: list[str], i: int, juntar: bool = True) -> int:
    """Renderiza o bloco que começa em `i` e devolve o índice da linha seguinte.
    `juntar`: títulos e parágrafos de introdução ficam na mesma página do que vem depois (tabela, parágrafo, imagem)."""
    s = linhas[i]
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
    if m := re.match(r"!\[(.*?)\]\((.*?)\)", s):
        caminho = (REL / m.group(2)).resolve()
        if caminho.exists():
            from PIL import Image
            w, h = Image.open(caminho).size
            if pdf.will_page_break(pdf.epw * h / w + 10):
                pdf.add_page()
            pdf.image(str(caminho), w=pdf.epw)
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
    if s.startswith("- "):
        pdf.set_font("A", "", 9.5)
        pdf.set_x(pdf.l_margin + 4)
        pdf.multi_cell(0, 5, "•  " + s[2:].replace("`", ""), markdown=True, new_x="LMARGIN", new_y="NEXT")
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
    return _unidade(linhas, j) if titulo else (i + 1, False)  # título + parágrafo: segue a cadeia do parágrafo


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


def para_pdf(md: str, destino: Path):
    pdf = Pdf(format="A4")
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


def main():
    modelo = (REL / "modelo.md").read_text(encoding="utf-8")
    v = variaveis()
    md = re.sub(r"\{\{(\w+)\}\}", lambda m: str(v[m.group(1)]), modelo)
    (REL / "relatorio.md").write_text(md, encoding="utf-8")
    para_pdf(md, REL / "relatorio.pdf")
    print("relatorio.md e relatorio.pdf gerados")


if __name__ == "__main__":
    main()
