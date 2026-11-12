"""fabricacao/folha_fabricacao.pdf: 1 pagina A4 para levar ao laboratorio (miniaturas, cotas, parametros, ferragens, passos, fotos)."""
from fpdf import FPDF

import parametros as p
from kit_leiame import FERRAGENS, LASER, PETG, PLA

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


def gerar(destino, rend, tempos):
    """tempos: dict com 'moldura' e 'teste' = (texto de tempo, gramas)."""
    pdf = FPDF("P", "mm", "A4")
    pdf.set_auto_page_break(False)
    pdf.set_margins(10, 8, 10)
    pdf.add_page()
    pdf.set_font("helvetica", "B", 15)
    pdf.set_xy(10, 8)
    pdf.cell(190, 7, "KIT MÍNIMO - folha de fabricação (Zonari / Maker Lab)")
    pdf.set_font("helvetica", "", 8.5)
    pdf.set_text_color(*CINZA)
    pdf.set_xy(10, 15)
    pdf.multi_cell(190, 3.8, "2 peças a laser (painel_frontal_tela, placa_rota) + 1 impressa 3D (moldura_display). Parâmetros de máquina = PONTO DE PARTIDA: confirmar no teste. Detalhes: kit_minimo/LEIA-ME.txt", new_x="LMARGIN")
    pdf.set_text_color(0)
    # miniaturas
    imgs = (("painel_frontal_tela (laser)", "kit_painel_dxf.png"), ("placa_rota (laser)", "kit_placa_dxf.png"), ("moldura + painel montados", "kit_montado.png"),
            ("TESTE: painel + kerf (laser)", "kit_teste_dxf.png"), ("TESTE: moldura (3D)", "kit_teste_3d.png"))
    for i, (leg, f) in enumerate(imgs):
        x = 10 + i * 38.5
        pdf.image(str(rend / f), x=x, y=23, w=36, h=34, keep_aspect_ratio=True)
        pdf.set_font("helvetica", "I", 7)
        pdf.set_xy(x, 57.5)
        pdf.cell(36, 3.5, leg, align="C")
    # coluna esquerda: cotas, ferragens
    y = _sec(pdf, 10, 64, 92, "Cotas principais (mm)")
    y = _linhas(pdf, 10, y, 92, [
        f"Painel: {p.CX_L:.0f} x {p.CX_A:.0f}, chapa {p.LASER_E:.0f}, cantos R3. Furos Ø{p.M3_FURO} a +-{p.PINO_DY:.0f} x +-{p.PINO_DZ:.0f} do centro.",
        f"Tela gravada: {p.EINK_VIS_L} x {p.EINK_VIS_A} (janela da moldura igual).",
        f"Moldura: {p.CX_L + 2 * p.FOLGA + 2 * p.MOLD_BORDA:.1f} x {p.CX_A + 2 * p.FOLGA + 2 * p.MOLD_BORDA:.1f} x {p.LASER_E + p.FOLGA + p.MOLD_LABIO + p.MOLD_E:.1f}; piso {p.MOLD_E:.0f}.",
        f"Rebaixo {p.CX_L + 2 * p.FOLGA:.1f} x {p.CX_A + 2 * p.FOLGA:.1f}, fundo {p.LASER_E + p.FOLGA + p.MOLD_LABIO:.1f}: folga {p.FOLGA} por lado (+{p.KERF_LASER / 2:.2f} do kerf; aceito {p.FOLGA_LADO[0]}-{p.FOLGA_LADO[1]}).",
        f"Escareado 90 graus Ø{p.M3_ESC_D} no piso: cabeça M3 fica rente."])
    y = _sec(pdf, 10, y + 1, 92, "Ferragens (lista exata)")
    y = _linhas(pdf, 10, y, 92, ["- " + f for f in FERRAGENS])
    y = _sec(pdf, 10, y + 1, 92, "Fixação (só as 2 peças)")
    y = _linhas(pdf, 10, y, 92, [
        "Parafuso entra pela FRENTE (cabeça escareada no piso) > moldura > painel > arruela > porca por trás.",
        f"Placa de rota ({p.PLACA_W:.0f} x {p.PLACA_H:.0f}, MDF 3): chapa frontal do sanduiche, 4 furos M6 fora da secao do totem; barras M6x{p.BARRA_L:.0f} + EVA 2 mm (comprar).",
        "Entrar com os 4 sem apertar; apertar em cruz só até firmar (MDF amassa, acrílico trinca)."])
    # coluna direita: parametros
    y2 = _sec(pdf, 108, 64, 92, "Laser CO2 40-60 W (ponto de partida)")
    ls = []
    for n, gv, gp, cv, cp, ps in LASER:
        ls += [f"{n}", f"  gravar (raster, 254-318 dpi): {gv}, {gp}", f"  cortar: {cv}, {cp}, {ps}"]
    y2 = _linhas(pdf, 108, y2, 92, ls + ["Gravar PRIMEIRO, cortar depois, sem mexer a chapa. Air assist ligado. No DXF preencher a gravação com regra PAR/ÍMPAR. Vermelho = corte, preto = gravação."], negrito_ate="MDF")
    y2 = _sec(pdf, 108, y2 + 1, 92, "Impressão 3D (ponto de partida)")
    y2 = _linhas(pdf, 108, y2, 92, [PETG.replace(" C ", " °C "), PLA.replace(" C", " °C"),
                                     f"Orientação: piso frontal na MESA, aro para cima, SEM suporte (STL e 3MF já orientados). Moldura ~{tempos['moldura'][0]}, ~{tempos['moldura'][1]:.0f} g; teste ~{tempos['teste'][0]}."])
    y2 = _sec(pdf, 108, y2 + 1, 92, "Kerf e ajustes (cad/parametros.py)")
    y2 = _linhas(pdf, 108, y2, 92, [
        "Cortar o quadrado de 20 mm do teste e medir: kerf = 20 - medido (esperado ~0,15).",
        "Painel aperta/não entra: aumentar FOLGA (0.3 > 0.4). Painel balança: FOLGA 0.25.",
        "M3 não passa no furo impresso: M3_FURO 3.5 > 3.6. Depois: cd cad; .venv/Scripts/python.exe gerar.py"])
    # passo a passo
    y = max(y, y2) + 1
    y = _sec(pdf, 10, y, 190, "Passo a passo")
    y = _linhas(pdf, 10, y, 190, [
        f"1) Imprimir teste_encaixe.stl (~{tempos['teste'][0]}) e cortar teste_encaixe.dxf na MESMA chapa das peças reais.",
        "2) Medir o quadrado (kerf); encaixar o canto do painel no canto da moldura; passar um M3 pelos dois furos; ver se a cabeça fica rente.",
        "3) Ajustar parâmetros se preciso; então cortar painel_frontal_tela e placa_rota (.dxf/.svg) e imprimir moldura_display.stl/.3mf.",
        "4) Montar com 4x M3x10 escareado + arruela + porca e fotografar."], tam=9.5, h=4.8)
    y = _sec(pdf, 10, y + 1, 190, "Checklist de fotos (salvar em campo/prototipo/)")
    pdf.set_font("helvetica", "", 9)
    for i, (n, d) in enumerate((("laser.jpg", "painel cortado/gravado + quadrado de kerf"), ("impressao_3d.jpg", "moldura impressa, por trás e pela frente"),
                                ("montado.jpg", "painel + moldura montados, tela visível pela janela"))):
        pdf.rect(12, y + 1.2 + i * 6, 3.5, 3.5)
        pdf.set_xy(18, y + i * 6)
        pdf.cell(180, 6, f"{n}  -  {d}")
    pdf.output(str(destino))
