"""Escreve fabricacao/LEIA-ME.txt: KIT MINIMO (fabricar agora) separado do CAD COMPLETO (opcional)."""
import parametros as p
from exportar import INFO, horas, gramas, fmt_tempo, laser_min

KIT_3D = ("moldura_display",)
KIT_LASER = ("painel_frontal_tela",)
MULT = {"abracadeira_frente": 2, "abracadeira_tras": 2, "calco_poste": 4}   # quantidade total (2 unidades)

PARAFUSOS = f"""Parafusos e insertos (CAD completo; contar 2 abracadeiras):
  M5x30 inox + porca M5 + arruela, 8x (2 abracadeiras x 4; producao: parafuso ANTIFURTO snake-eye/pino)
  UNIDADE DE LEITURA: M3x16, 4x (moldura + painel + pinos da caixa; producao: M3 antifurto com pino) | M3x12, 4x (caixa -> bloco da abracadeira)
  UNIDADE SUPERIOR: M3x12, 4x (caixa eletronica -> bloco) | M3x16, 4x (tampa -> pinos) | M3x12, 2x (cunha solar) | M3x12 + porca M3, 2x (alojamento LED/PIR) | M3x12 + porca M3, 2x (braco do espelho)
  Insertos de latao M3 (rosca a quente, 4,0 x 5 mm) OPCIONAIS: nos pinos das caixas e nos furos dos blocos.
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
    t += [f"Poste: D{p.POSTE_D:.0f} mm (circunferencia {p.POSTE_CIRC:.0f} mm; PADRAO = estimativa, faixa suportada D{p.POSTE_D_MIN:.0f}-{p.POSTE_D_MAX:.0f}) | placa {p.PLACA_L:.0f}x{p.PLACA_A:.0f}x{p.PLACA_E:.0f} mm",
          f"Ordem vertical no poste (mm do chao): tela e-ink centro {p.Z_TELA_C:.0f} (altura dos olhos) < placa SPTrans {p.Z_PLACA0:.0f}-{p.Z_PLACA1:.0f} < unidade superior {p.Z_SUP0:.0f}-{p.Z_SUP_TOPO:.0f} (fora do alcance).",
          "Duas unidades, cada uma com a MESMA abracadeira + calco. Eletroduto metalico D20 liga as duas (so representado nos renders).", ""]
    t += ["=" * 78, "KIT MINIMO (FABRICAR AGORA) - rubrica: 1 peca a laser + 1 peca impressa. Montadas = prototipo da UNIDADE DE LEITURA.", "=" * 78, "",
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
    t += ["", f"  TEMPO TOTAL DO KIT MINIMO: impressao ~{fmt_tempo(h)} + laser ~{m:.0f} min (ESTIMATIVAS).", "",
          f"ENCAIXE (so as 2 pecas, sem caixa): o painel de {p.LASER_E:.0f} mm assenta no rebaixo da moldura ({p.CX_L + 2 * p.FOLGA:.1f} x {p.CX_A + 2 * p.FOLGA:.1f} mm = painel + folga {p.FOLGA} mm por lado; profundidade {p.LASER_E + p.FOLGA + p.MOLD_LABIO:.1f} mm). A tela gravada aparece pela janela {p.EINK_VIS_L:.1f} x {p.EINK_VIS_A:.2f} mm.",
          f"  Os 4 furos M3 (passagem {p.M3_FURO} no painel e na moldura) estao alinhados (mesmos pinos: +-{p.PINO_DY:.0f} x +-{p.PINO_DZ:.0f} mm). Prototipo isolado: 4x M3x{p.PARAFUSO_L:.0f} ESCAREADO (escareado 90 graus no piso, cabeca rente) + arruela + porca M3; na caixa: 4x M3x16. Detalhes: kit_minimo/LEIA-ME.txt.",
          "  Fotografar: montado de frente (tela gravada na janela) e separado (moldura por tras + painel).", ""]
    t += ["=" * 78, "CAD COMPLETO (OPCIONAL) - restante das unidades; STL/DXF gerados, nada precisa ser fabricado.", "=" * 78, "",
          "IMPRESSAO 3D (impressao_3d/*.stl). abracadeira_frente/tras e calco_poste valem para AS DUAS unidades (abracadeiras 2x cada; calco_poste.stl e UMA meia-casca: 4x no total).",
          f"Folga de encaixe: {p.FOLGA} mm."]
    tot = h
    grupos = (("UNIDADE DE LEITURA", ("caixa_display",)),
              ("UNIDADE SUPERIOR", ("caixa_eletronica", "suporte_solar_inclinado", "alojamento_led_pir", "moldura_espelho")),
              ("COMUNS (abracadeira + calco, por unidade)", ("abracadeira_frente", "abracadeira_tras", "calco_poste")))
    for tit, ns in grupos:
        t.append(f" {tit}:")
        for n in ns:
            t += _linha_3d(n, *s3[n])
            tot += horas(s3[n][1], n) * MULT.get(n, 1)
    t += [f"  Total CAD completo (kit + restante, com quantidades): ~{tot:.0f} h de impressao.", "",
          f"Abracadeira: furo da luva dimensionado para D{p.POSTE_D_MAX:.0f}; o calco de TPU compensa o poste menor (espessura {p.CALCO_E:.1f} mm para D{p.POSTE_D:.0f}; ~20 mm em D{p.POSTE_D_MIN:.0f}; 0 em D{p.POSTE_D_MAX:.0f}).",
          "Medido o poste real: ajustar POSTE_CIRC em parametros.py e rodar gerar.py (o calco se recalcula).", "", "LASER (CAD completo):"]
    for n, d in laser.items():
        if n not in KIT_LASER:
            t.append(_linha_laser(n, d))
    t += ["Convencao: VERMELHO = CORTE (DXF layer CORTE cor 1; SVG stroke #ff0000)",
          "           PRETO    = GRAVACAO (DXF layer GRAVACAO cor 7; SVG fill #000000). No DXF a gravacao sao contornos: preencher (fill) no software.",
          "Unidades mm. Texto convertido em curvas (sem fonte).", "", PARAFUSOS, "",
          f"Unidade de leitura (producao): caixa reforcada (parede {p.CX_E} mm), e-ink no rebaixo da placa-suporte, janela de policarbonato 6 mm no lugar do painel de laser, parafusos antifurto; sem bateria nem eletronica exposta. Cabo entra pelo prensa-cabo lateral +Y (D{p.PRENSA_D:.0f}).",
          f"Unidade superior: caixa eletronica {p.EL_L:.0f}x{p.EL_A:.0f}x{p.EL_P:.0f} mm (ESP32, controlador solar, 18650) fechada pela tampa a laser; cunha solar {p.SOL_ANG:.0f} graus (latitude de SP), face para o norte, painel ~3 W / 6 V colado no bolsao.",
          f"Espelho: D{p.ESPELHO_D:.0f} mm, aro inclinado {p.ESP_PITCH:.0f} graus PARA BAIXO e girado {p.ESP_YAW:.0f} graus para fora do poste: quem espera sob a unidade (olhos ~1,6 m) enxerga a calcada atras/esquina.",
          "Producao: policarbonato anti-impacto, parafuso antifurto."]
    (pasta / "LEIA-ME.txt").write_text(chr(10).join(t) + chr(10), encoding="utf-8")
