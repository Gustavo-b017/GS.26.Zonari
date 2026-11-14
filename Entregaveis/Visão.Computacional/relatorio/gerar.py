"""Gera relatorio.md (a partir de modelo.md + números de resultados/) e relatorio.pdf (fpdf2).
Uso, dentro de Entregaveis/Visão.Computacional:  python -m relatorio.gerar"""
import os
import json
import re
from urllib.parse import unquote
from pathlib import Path

from fpdf import FPDF

from geo.logradouros import LOGRADOUROS
from pipeline.preprocessamento import PADRAO

RAIZ = Path(__file__).resolve().parent.parent

# ---- Identificação do trabalho: ÚNICO lugar a editar (capa e rodapé do PDF) ----
NOME = "Gustavo Bezerra Assumção"
RM = "RM 553076"
DISCIPLINA = "Applied Computer Vision (Visão Computacional)"
PROFESSOR = "Wilians Douglas Conde Souza"
TURMA = "4ESPR"
PROJETO = "Zonari (Global Solution FIAP 2026 - CitizenTech)"
REPO_URL = "https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Vis%C3%A3o.Computacional"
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


def variaveis() -> dict:
    m = json.loads((RAIZ / "resultados" / "metricas.json").read_text(encoding="utf-8"))
    p = lambda x: f"{x:.0%}".replace("%", "%")
    g, v = m["geral"], {}
    v.update(n=g["n"], emp=p(g["acc_empresa"]), persp=p(g["perspectiva_ok"]), iou=f"{g['iou_medio']:.3f}",
             logr=p(g["acc_campo_normalizado"]["logradouro"]), num=p(g["acc_campo_normalizado"]["numero"]),
             cep=p(g["acc_campo_normalizado"]["cep"]), bairro=p(g["acc_campo_normalizado"]["bairro"]),
             cidade=p(g["acc_campo_normalizado"]["cidade"]), uf=p(g["acc_campo_normalizado"]["uf"]),
             compl=p(g["acc_campo_normalizado"]["complemento"]),
             logr_ex=p(g["acc_campo_exato"]["logradouro"]), cep_ex=p(g["acc_campo_exato"]["cep"]),
             comp=p(g["acc_endereco_completo_normalizado"]), lnc=p(g["acc_logradouro+numero+cep"]),
             cer=f"{g['cer_medio_endereco']:.3f}", cerl=f"{g['cer_medio_logradouro']:.3f}",
             h3=p(g["acc_h3"]), tempo=f"{g['tempo_medio_s']:.1f}")
    for e, d in m["por_empresa"].items():
        v.update({f"{e}_h3": p(d["acc_h3"]), f"{e}_comp": p(d["acc_endereco_completo_normalizado"]),
                  f"{e}_emp": p(d["acc_empresa"])})
    for k, d in m["por_distorcao"].items():
        v.update({f"{k}_h3": p(d["acc_h3"]), f"{k}_comp": p(d["acc_endereco_completo_normalizado"]),
                  f"{k}_persp": p(d["perspectiva_ok"])})
    falhas = [l for l in m["imagens"] if not all(l["norm"].values())]
    v["falhas"] = "\n".join(f"- `{l['id']}`: campos errados = {', '.join(c for c, ok in l['norm'].items() if not ok)}"
                            for l in falhas) or "- nenhuma"
    v["n_falhas"] = len(falhas)
    ok = [l["confianca_endereco"] for l in m["imagens"] if all(l["norm"].values())]
    v["conf_ok"] = f"{sum(ok) / len(ok):.2f}"
    v["conf_erro"] = ", ".join(f"{l['id']}: {l['confianca_endereco']:.2f}" for l in falhas) or "-"
    pf = [l["id"] for l in m["imagens"] if not l["perspectiva_ok"]]
    v["n_persp_falha"], v["persp_falhas"] = len(pf), ", ".join(f"`{x}`" for x in pf) or "-"
    v["persp_txt"] = f"{len(pf)} imagem" if len(pf) == 1 else f"{len(pf)} imagens"
    v["falhas_txt"] = "1 imagem" if len(falhas) == 1 else f"{len(falhas)} imagens"
    a = json.loads((RAIZ / "resultados" / "ablacao.json").read_text(encoding="utf-8"))
    pad = next(r for n, r in a.items() if n.endswith(PADRAO) and "perspectiva" not in n)
    sem = next(r for n, r in a.items() if "sem correção" in n)
    v.update(abl_pad_comp=f"{pad['endereco_completo']:.0%}", abl_sem_comp=f"{sem['endereco_completo']:.0%}",
             abl_sem_emp=f"{sem['empresa']:.0%}", abl_sem_h3=f"{sem['h3']:.0%}", abl_pad_h3=f"{pad['h3']:.0%}")
    v.update(integrante=f"{NOME} - {RM}", nome=NOME, rm=RM, disciplina=DISCIPLINA, professor=PROFESSOR, turma=TURMA,
             projeto=PROJETO, repo_url=REPO_URL)
    rob = RAIZ / "resultados" / "robustez.md"
    v["tabela_robustez"] = rob.read_text(encoding="utf-8")
    pulos = json.loads((RAIZ / "resultados" / "robustez.json").read_text(encoding="utf-8"))["puladas"]
    v["robustez_puladas"] = ("Variantes puladas por falta de fonte no sistema: " + ", ".join(pulos) + ".") if pulos else "Nenhuma variante foi pulada."
    for e in ("enel", "sabesp", "claro"):
        v[f"etapas_{e}"] = f"../resultados/etapas_{e}.png"
    v["n_logr"] = len(LOGRADOUROS)
    v["conf_min_ok"] = f"{min(ok):.2f}"
    v["tabela_metricas"] = (RAIZ / "resultados" / "metricas.md").read_text(encoding="utf-8")
    v["tabela_ablacao"] = (RAIZ / "resultados" / "ablacao.md").read_text(encoding="utf-8")
    ex = sorted((RAIZ / "resultados" / "exemplos").glob("*.png"))
    for i, nome in enumerate(["enel", "sabesp", "claro"], 1):
        achado = [x for x in ex if x.name.startswith(nome)]
        v[f"img{i}"] = f"../resultados/exemplos/{achado[0].name}" if achado else ""
    return v


class Pdf(FPDF):
    def footer(self):
        self.set_y(-12)
        self.set_font("A", "", 8)
        self.cell(0, 8, f"Zonari - Visão Computacional - {NOME} ({RM}) - pág. {self.page_no()}", align="C")


def para_pdf(md: str, destino: Path):
    pdf = Pdf(format="A4")
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(True, 16)
    for est in ("", "B", "I", "BI"):
        pdf.add_font("A", est, _fonte(est))
    pdf.add_font("M", "", _fonte("M"))
    pdf.add_page()
    linhas, i = md.split("\n"), 0
    while i < len(linhas):
        s = linhas[i]
        if s.startswith("```"):
            i += 1
            bloco = []
            while not linhas[i].startswith("```"):
                bloco.append(linhas[i]); i += 1
            pdf.set_font("M", "", 8)
            pdf.set_fill_color(240, 242, 245)
            pdf.multi_cell(0, 4, "\n".join(bloco), fill=True)
            pdf.ln(2)
        elif s.startswith("|"):
            tab = []
            while i < len(linhas) and linhas[i].startswith("|"):
                if not re.fullmatch(r"\|[-| ]+\|", linhas[i]):
                    tab.append([c.strip() for c in linhas[i].strip("|").split("|")])
                i += 1
            i -= 1
            pdf.set_font("A", "", 7 if len(tab[0]) > 7 else 8.5)
            # largura de coluna ~ maior palavra da coluna (cabeçalhos longos quebram entre palavras, não no meio)
            larg = [max(max((len(w) for w in lin[k].split()), default=1) for lin in tab) + 2 for k in range(len(tab[0]))]
            with pdf.table(first_row_as_headings=True, line_height=4.5 if len(tab[0]) > 7 else 5.2,
                           text_align="LEFT", col_widths=tuple(larg)) as t:
                for lin in tab:
                    r = t.row()
                    for c in lin:
                        r.cell(c.replace("**", ""))
            pdf.ln(3)
        elif m := re.match(r"!\[(.*?)\]\((.*?)\)", s):
            caminho = (RAIZ / "relatorio" / m.group(2)).resolve()
            if caminho.exists():
                pdf.image(str(caminho), w=pdf.epw)
                pdf.set_font("A", "I", 8)
                pdf.multi_cell(0, 4, m.group(1)); pdf.ln(2)
        elif m := re.fullmatch(r"\[(.*?)\]\((.*?)\)", s):  # link sozinho na linha: texto decodificado, href codificado
            pdf.set_font("A", "", 9.5)
            pdf.set_text_color(0, 60, 160)
            pdf.write(5, unquote(m.group(1)).replace("https://", ""), link=m.group(2))
            pdf.set_text_color(0, 0, 0)
            pdf.ln(7)
        elif s.startswith("#"):
            nivel = len(s) - len(s.lstrip("#"))
            seguintes = [x for x in linhas[i + 1:] if x.strip()][:2]  # título, (texto) e imagem ficam juntos
            if any(x.startswith("![") for x in seguintes) and pdf.will_page_break(140):  # título não fica órfão antes da imagem
                pdf.add_page()
            if nivel > 1 and pdf.will_page_break(40):  # título não fica no pé da página com o conteúdo na seguinte
                pdf.add_page()
            pdf.set_font("A", "B", {1: 18, 2: 13.5, 3: 11}[nivel])
            pdf.ln(3 if nivel > 1 else 0)
            pdf.multi_cell(0, 7 if nivel < 3 else 6, s.lstrip("# ").strip(), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
        elif s.startswith("- "):
            pdf.set_font("A", "", 9.5)
            pdf.set_x(pdf.l_margin + 4)
            pdf.multi_cell(0, 5, "•  " + s[2:].replace("`", ""), markdown=True, new_x="LMARGIN", new_y="NEXT")
        elif s.strip():
            pdf.set_font("A", "", 9.5)
            pdf.multi_cell(0, 5, s.replace("`", ""), markdown=True, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1.5)
        i += 1
    pdf.output(str(destino))


def main():
    modelo = (RAIZ / "relatorio" / "modelo.md").read_text(encoding="utf-8")
    v = variaveis()
    md = re.sub(r"\{\{(\w+)\}\}", lambda m: str(v[m.group(1)]), modelo)
    (RAIZ / "relatorio" / "relatorio.md").write_text(md, encoding="utf-8")
    para_pdf(md, RAIZ / "relatorio" / "relatorio.pdf")
    print("relatorio.md e relatorio.pdf gerados")


if __name__ == "__main__":
    main()
