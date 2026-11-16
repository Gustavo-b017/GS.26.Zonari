"""Escreve fabricacao/LEIA-ME.txt: arquivos de PRODUCAO em tamanho real (nao fabricados agora; o fabricado e a maquete 1:10 em fabricacao/maquete/)."""
import parametros as p
from exportar import INFO, horas, gramas, fmt_tempo, laser_min

KIT_3D = ("moldura_display",)
KIT_LASER = ("painel_frontal_tela", "placa_rota")
MULT = {}   # quantidade total por STL (todas as pecas impressas existem 1x)

PARAFUSOS = f"""Parafusos e ferragens (CAD completo):
  SANDUICHE (fixacao sem furar o totem): 8x barra roscada M6 de {p.BARRA_L:.0f} mm (4 na leitura + 4 no topo; inox, producao: porca ANTIFURTO/trava) | 16x porca M6 | 16x arruela larga M6 (Ø18) | tira de EVA/borracha antiderrapante 2 mm (comprar; 2 tiras por chapa, face de dentro)
  UNIDADE DE LEITURA: M3x16, 4x (moldura + painel + pinos da caixa; producao: M3 antifurto com pino) | M3x10 + porca M3 BAIXA (DIN 439, {p.M3_PORCA_BAIXA} mm), 4x (caixa -> chapa traseira; a porca cabe na folga de {p.EVA_E:.0f} mm de EVA)
  UNIDADE SUPERIOR: M3x12 + porca M3, 4x (caixa eletronica -> chapeu_topo; montar na bancada, porca dentro da caixa) | M3x16, 4x (tampa -> pinos) | M3x12, 2x (cunha solar) | M3x12 + porca M3, 2x (alojamento LED/PIR -> aba do chapeu, porca embaixo da aba) | M3x12 + porca M3, 2x (braco do espelho)
  Insertos de latao M3 (rosca a quente, 4,0 x 5 mm) OPCIONAIS: nos pinos das caixas.
  Comprar: espelho convexo acrilico D{p.ESPELHO_D:.0f} mm (flecha ~10 mm) | painel solar ~3 W / 6 V (ESTIMATIVA {p.SOL_L:.0f}x{p.SOL_C:.0f}x{p.SOL_E:.0f} mm: confirmar) | e-ink 7,5 pol Waveshare + driver | eletroduto metalico D{p.CONDUITE_D:.0f} mm."""


def _linha_3d(n, e, v):
    mat, enc, sup, _ = INFO[n]
    return [f"  {n}.stl: {e[0]:.1f} x {e[1]:.1f} x {e[2]:.1f} mm | {v:.0f} cm3 | ~{fmt_tempo(horas(v, n))}, ~{gramas(v, n):.0f} g (ESTIMATIVA +-40%)",
            f"      material: {mat} | {enc} | {sup}"]


def _linha_laser(n, d):
    ob = []
    if d["girou"]:
        ob.append("girada 90 graus para caber")
    if d["escala"] < 1:
        ob.append(f"ESCALA {d['escala']:.3f} (nao cabia na chapa)")
    return f"  {n}.dxf/.svg: {d['w']:.1f} x {d['h']:.1f} mm | corte {d['corte_mm']:.0f} mm, gravacao {d['grav_mm2']:.0f} mm2 | ~{laser_min(d):.0f} min {'; '.join(ob)}"


def leia_me(stl, laser, lt, pasta):
    s3 = {n: (e, v) for n, e, v in stl}
    t = ["FABRICACAO - Zonari (Maker Lab). Gerado por cad/gerar.py; NAO editar a mao.", ""]
    t += [f"Totem retangular oco: {p.TOTEM_L:.0f} x {p.TOTEM_P:.0f} x {p.TOTEM_A:.0f} mm, parede {p.TOTEM_PAREDE:.0f} (MEDIDO COM TRENA 2026-11-16; faixa suportada {p.TOTEM_L_MIN:.0f}-{p.TOTEM_L_MAX:.0f} x {p.TOTEM_P_MIN:.0f}-{p.TOTEM_P_MAX:.0f}). Nao se fura o totem.",
          f"Fixacao [DECIDIDO 2026-11-12]: SANDUICHE de chapas a laser (MDF 3 mm) mais largas que o totem ({p.PLACA_W:.0f} mm), prensadas por 4 barras roscadas M6x{p.BARRA_L:.0f} por unidade, que passam pelos lados (a +-{p.BARRA_Y:.0f} mm do eixo, fora da secao maxima {p.TOTEM_L_MAX:.0f}); EVA 2 mm na face de dentro.",
          f"Face frontal: icones intactos (cadeirante centro {p.CAD_C:.0f}, onibus centro {p.BUS_C:.0f}, topo {p.BUS_C + p.BUS_D / 2:.0f}); zona proibida a pecas: {p.ZONA_FRONTAL[0]:.0f}-{p.ZONA_FRONTAL[1]:.0f} mm, exceto a placa de rota.",
          f"Unidade de LEITURA: sanduiche z {p.PLACA_Z0:.0f}-{p.PLACA_Z1:.0f} (placa_rota na FRENTE, gravada, no lugar da folha; chapa_traseira na face TRASEIRA carrega a caixa); tela centro {p.Z_TELA_C:.0f} mm.",
          f"Unidade SUPERIOR (\"chapeu\"): chapeu_topo (horizontal, sobre o topo {p.TOTEM_A:.0f}) + 2 chapa_vertical_topo (z {p.VERT_Z0:.0f}-{p.TOTEM_A:.0f}, U invertido, linguetas nos rasgos do chapeu); pilha {p.Z_SUP0:.0f}-{p.Z_SUP_TOPO:.0f} (LED/PIR sob a aba, espelho a {p.Z_SUP0:.0f} mm, painel solar a {p.SOL_ANG:.0f} graus como telhado).",
          "PRODUCAO: o chapeu + chapas verticais viram UMA chapa de aluminio dobrada em U (o laser/MDF e a versao de prototipo); chapas de leitura em aluminio ou policarbonato. Eletroduto metalico D20 pela face traseira liga as duas unidades (so representado nos renders).", ""]
    t += ["=" * 78, "PRODUCAO EM TAMANHO REAL (painel + moldura + placa de rota): NAO e o fabricado agora. FABRICADO AGORA = MAQUETE 1:10: ver fabricacao/maquete/LEIA-ME.txt.", "=" * 78, "",
          "IMPRESSAO 3D - FDM Bambu Lab (cubo max 250 mm), 0,2 mm; estanque (watertight), ja na orientacao de impressao."]
    h = 0.0
    for n in KIT_3D:
        t += _linha_3d(n, *s3[n])
        h += horas(s3[n][1], n)
    t += ["  PECA DE TESTE (fabricar ANTES, ~minutos): canto da moldura com o rebaixo e o furo M3 reais"]
    t += _linha_3d("teste_encaixe", *s3["teste_encaixe"])
    t += ["  Dica: se faltar tempo, fatiar a 0,28 mm (~-30% de tempo) e 2 paredes.", "",
          f"LASER - MDF ou acrilico {p.LASER_E} mm, area util {p.CHAPA_MAX[0]:.0f}x{p.CHAPA_MAX[1]:.0f} mm; gravar primeiro, cortar depois."]
    m = 0.0
    for n in KIT_LASER:
        t.append(_linha_laser(n, laser[n]))
        m += laser_min(laser[n])
    t += ["  PECA DE TESTE (cortar ANTES): canto do painel + 3 linhas de gravacao + quadrado de 20 mm para medir o kerf", _linha_laser("teste_encaixe", lt)]
    t += ["", f"  TEMPO DO GRUPO (tamanho real): impressao ~{fmt_tempo(h)} + laser ~{m:.0f} min (ESTIMATIVAS).", "",
          f"ENCAIXE (so as 2 pecas, sem caixa): o painel de {p.LASER_E:.0f} mm assenta no rebaixo da moldura ({p.CX_L + 2 * p.FOLGA:.1f} x {p.CX_A + 2 * p.FOLGA:.1f} mm = painel + folga {p.FOLGA} mm por lado; profundidade {p.LASER_E + p.FOLGA + p.MOLD_LABIO:.1f} mm). A tela gravada aparece pela janela {p.EINK_VIS_L:.1f} x {p.EINK_VIS_A:.2f} mm.",
          f"  Os 4 furos M3 (passagem {p.M3_FURO} no painel e na moldura) estao alinhados (mesmos pinos: +-{p.PINO_DY:.0f} x +-{p.PINO_DZ:.0f} mm). Prototipo isolado: 4x M3x{p.PARAFUSO_L:.0f} ESCAREADO (escareado 90 graus no piso, cabeca rente) + arruela + porca M3; na caixa: 4x M3x16.",
          "  Fotografar: montado de frente (tela gravada na janela) e separado (moldura por tras + painel).", ""]
    t += ["=" * 78, "CAD COMPLETO (OPCIONAL) - restante das unidades; STL/DXF gerados, nada precisa ser fabricado.", "=" * 78, "",
          "IMPRESSAO 3D (impressao_3d/*.stl): so as caixas e acessorios; a fixacao e toda a laser (sanduiche).",
          f"Folga de encaixe: {p.FOLGA} mm."]
    tot, totg = h, gramas(s3['moldura_display'][1], 'moldura_display')
    grupos = (("UNIDADE DE LEITURA", ("caixa_display",)),
              ("UNIDADE SUPERIOR", ("caixa_eletronica", "suporte_solar_inclinado", "alojamento_led_pir", "moldura_espelho")),
              )
    for tit, ns in grupos:
        t.append(f" {tit}:")
        for n in ns:
            t += _linha_3d(n, *s3[n])
            tot += horas(s3[n][1], n) * MULT.get(n, 1)
            totg += gramas(s3[n][1], n) * MULT.get(n, 1)
    t += [f"  Total CAD completo (grupo acima + restante, com quantidades): ~{tot:.0f} h e ~{totg:.0f} g de filamento (ESTIMATIVA).", "",
          f"Sanduiche: as chapas cobrem L {p.TOTEM_L_MIN:.0f}-{p.TOTEM_L_MAX:.0f} e as barras de {p.BARRA_L:.0f} mm cobrem P {p.TOTEM_P_MIN:.0f}-{p.TOTEM_P_MAX:.0f} (EVA 2 mm + chapas 3 mm + arruela + porca); ajustar o aperto das porcas, nao a chapa.",
          "Outro totem da rede com secao diferente: ajustar TOTEM_L/TOTEM_P em parametros.py (dentro da faixa suportada) e rodar gerar.py.", "", "LASER (CAD completo):"]
    tl = sum(laser_min(laser[n]) for n in KIT_LASER)
    for n, d in laser.items():
        if n not in KIT_LASER:
            t.append(_linha_laser(n, d) + (" | CORTAR 2x (frente e tras)" if n == "chapa_vertical_topo" else ""))
            tl += laser_min(d) * (2 if n == "chapa_vertical_topo" else 1)
    t.append(f"  Total de laser do CAD completo (grupo acima + restante, com quantidades): ~{tl:.0f} min (ESTIMATIVA; cada chapa tem ~5 min de preparo).")
    t += ["Convencao: VERMELHO = CORTE (DXF layer CORTE cor 1; SVG stroke #ff0000)",
          "           PRETO    = GRAVACAO (DXF layer GRAVACAO cor 7; SVG fill #000000). No DXF a gravacao sao contornos: preencher (fill) no software.",
          "Unidades mm. Texto convertido em curvas (sem fonte).", "", PARAFUSOS, "",
          f"Unidade de leitura (producao): caixa reforcada (parede {p.CX_E} mm), e-ink no rebaixo da placa-suporte, janela de policarbonato 6 mm no lugar do painel de laser, parafusos antifurto; sem bateria nem eletronica exposta. Cabo entra pelo prensa-cabo lateral +Y (D{p.PRENSA_D:.0f}).",
          f"Unidade superior: caixa eletronica {p.EL_L:.0f}x{p.EL_A:.0f}x{p.EL_P:.0f} mm (ESP32, controlador solar, 18650) fechada pela tampa a laser; cunha solar {p.SOL_ANG:.0f} graus (latitude de SP), face para o norte, painel ~3 W / 6 V colado no bolsao.",
          f"Espelho: D{p.ESPELHO_D:.0f} mm, aro inclinado {p.ESP_PITCH:.0f} graus PARA BAIXO e girado {p.ESP_YAW:.0f} graus para fora do totem: quem espera sob a unidade (olhos ~1,6 m) enxerga a calcada atras/esquina.",
          "Producao: policarbonato anti-impacto, parafuso antifurto."]
    (pasta / "LEIA-ME.txt").write_text(chr(10).join(t) + chr(10), encoding="utf-8")
