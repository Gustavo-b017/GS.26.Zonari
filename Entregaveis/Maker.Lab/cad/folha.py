"""fabricacao/folha_fabricacao.pdf: 1 pagina A4 da MAQUETE 1:10: a peca fabricada e maquete_completa.stl (impressao 3D); kit e chapas sao opcionais."""
from fpdf import FPDF

import parametros as p

AZUL, CINZA = (20, 50, 90), (90, 90, 90)


def _sec(pdf, x, y, w, titulo):
    pdf.set_xy(x, y)
    pdf.set_font("helvetica", "B", 9.5)
    pdf.set_text_color(*AZUL)
    pdf.cell(w, 5, titulo, border="B")
    pdf.set_text_color(0)
    return y + 6.5


def _linhas(pdf, x, y, w, linhas, tam=9, h=4.3, negrito_ate=None):
    pdf.set_font("helvetica", "", tam)
    pdf.set_xy(x, y)
    for i, l in enumerate(linhas):
        pdf.set_x(x)
        if negrito_ate and l.startswith(negrito_ate):
            pdf.set_font("helvetica", "B", tam)
        pdf.multi_cell(w, h, l, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("helvetica", "", tam)
    return pdf.get_y() + 1.5


def gerar(destino, rend, res, tempos):
    """res: retorno de maquete.gerar; tempos = (h kit, g kit, h bloco, g bloco, min laser)."""
    hk, gk, hb, gb, lm = tempos
    S, E = p.ESCALA_MAQUETE, p.CHAPA_MAQUETE_E
    pdf = FPDF("P", "mm", "A4")
    pdf.set_auto_page_break(False)
    pdf.set_margins(10, 8, 10)
    pdf.add_page()
    pdf.set_font("helvetica", "B", 15)
    pdf.set_xy(10, 8)
    pdf.cell(190, 7, "MAQUETE 1:10 - folha de fabricação (Zonari / Maker Lab)")
    pdf.set_font("helvetica", "", 8.5)
    pdf.set_text_color(*CINZA)
    pdf.set_xy(10, 15)
    pdf.multi_cell(190, 3.8, "Única peça fabricada: maquete_completa.stl (impressão 3D). Kit e chapas a laser são arquivos opcionais de reprodução. Totem encurtado (friso no corte), tudo do sanduíche para cima em escala. Parâmetros de máquina = PONTO DE PARTIDA: confirmar no teste. Detalhes: maquete/LEIA-ME.txt", new_x="LMARGIN")
    pdf.set_text_color(0)
    pdf.image(str(rend / "maquete_montada.png"), x=10, y=23, w=118, h=88, keep_aspect_ratio=True)
    pdf.image(str(rend / "maquete_explodida.png"), x=132, y=23, w=68, h=62, keep_aspect_ratio=True)
    pdf.image(str(rend / "maquete_teste_dxf.png"), x=140, y=88, w=52, h=22, keep_aspect_ratio=True)
    pdf.set_font("helvetica", "I", 7)
    pdf.set_xy(132, 110)
    pdf.cell(68, 3.5, "teste de encaixe (opcional, laser): rasgo + lingueta + furo de pino", align="C")
    y = _sec(pdf, 10, 116, 92, "Peça fabricada e arquivos (estimativas)")
    st = res["stl"]
    ls = ["FABRICADA (impressão 3D, tudo fundido, com suporte): " + f"maquete_completa.stl, ~{tempos_fmt(hb)}, ~{gb:.0f} g",
          "Opcional, não fabricado, kit 3D: " + ", ".join(n for n in st if n != "maquete_completa") + f" (~{tempos_fmt(hk)}, ~{gk:.0f} g).",
          f"Opcional, não fabricado, chapas a laser de {E:g} mm: " + ", ".join(res["laser"]) + f" (~{lm:.0f} min)."]
    y = _linhas(pdf, 10, y, 92, ls)
    y = _sec(pdf, 10, y + 1, 92, "Pinos e chapas")
    y = _linhas(pdf, 10, y, 92, [f"8x arame/clipe de O{p.PINO_D_M:g} mm cortado a {p.MAQ_PINO_L:g} mm; furos O{p.FURO_PINO_M:g} mm a +-{p.BARRA_Y * S:g} mm do eixo, fora da seção do totem, a >= 1 mm da borda.",
                                  f"Chapas alargadas para {p.MAQ_PLACA_W:g} mm (real 30). Texto da placa de rota >= {p.MAQ_TEXTO_MIN:g} mm (aumentado). Totem {p.TOTEM_L * S:g} x {p.TOTEM_P * S:g} mm, base {p.MAQ_BASE[0]:.0f} x {p.MAQ_BASE[1]:.0f} x {p.MAQ_BASE[2]:.0f}."])
    y2 = _sec(pdf, 108, 116, 92, "Impressão")
    y2 = _linhas(pdf, 108, y2, 92, [
        "Imprimir maquete_completa.stl com suporte (PETG/PLA, 0,12 mm, 2 perímetros).",
        "A atividade aceita um único processo; a equipe usa só a impressão 3D.",
        "Kit e chapas: montagem opcional, ver maquete/LEIA-ME.txt."])
    y = max(y, y2) + 1
    y = _sec(pdf, 10, y, 190, "Checklist de fotos (salvar em campo/prototipo/)")
    pdf.set_font("helvetica", "", 9)
    for i, (n, d) in enumerate((("maquete_completa.jpg", "peça fabricada (obrigatória)"), ("no_totem.jpg", "maquete ao lado da foto do totem (opcional)"))):
        pdf.rect(12, y + 1.2 + i * 6, 3.5, 3.5)
        pdf.set_xy(18, y + i * 6)
        pdf.cell(180, 6, f"{n}  -  {d}")
    pdf.output(str(destino))


def tempos_fmt(h):
    return f"{int(h)} h {int(round((h % 1) * 60)):02d} min"
