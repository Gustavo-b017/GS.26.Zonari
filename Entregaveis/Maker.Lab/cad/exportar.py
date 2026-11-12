"""Exporta STL, valida (watertight/manifold, caixa limite) e escreve o LEIA-ME da fabricacao."""
import parametros as p

# material / impressao / suporte por peca (ordem = chave do dict de impressao)
INFO = {
    "abracadeira_frente": ("PETG (ou ASA, externa)", "4 paredes, 30%", "sem suporte (orelhas apoiadas na mesa)"),
    "abracadeira_tras": ("PETG (ou ASA, externa)", "4 paredes, 30%", "sem suporte; bolsos sextavados de porca em ponte curta"),
    "calco_poste": ("TPU 95A (ou borracha EPDM cortada a gabarito)", "3 paredes, 15% gyroid", "sem suporte; IMPRIMIR 2x (uma por metade)"),
    "suporte_solar_inclinado": ("PETG (ou ASA, externa)", "3 paredes, 20%", "SUPORTE sob o teto inclinado de 23 graus (arvore, so toca a peca)"),
    "caixa_display": ("PETG (ou ASA, externa)", "3 paredes, 20%", "sem suporte (frente para cima); passagem do cabo flat em ponte curta"),
    "moldura_display": ("PETG preto fosco", "3 paredes, 25%", "sem suporte"),
    "alojamento_led_pir": ("PETG (ou ASA, externa)", "3 paredes, 20%", "SUPORTE sob a aba de fixacao (ou imprimir de ponta-cabeca)"),
    "moldura_espelho": ("PETG (ou ASA, externa)", "4 paredes, 30%", "SUPORTE sob o aro e o braco (aro inclinado 18 graus + giro 25 graus)"),
}
DENS = {"calco_poste": 1.21}
CM3_H = 25.0   # vazao media efetiva (cm3/h de volume depositado) em FDM 0,2 mm, perfil padrao Bambu; +15% suporte/trajeto

PARAFUSOS = """Parafusos e insertos (por modulo):
  M5x30 inox + porca M5 + arruela, 4x  (abraçadeira; na produção: parafuso ANTIFURTO snake-eye/pino)
  M3x20, 4x   (moldura + painel frontal + caixa, nos 4 pinos dos cantos)
  M3x12, 4x   (caixa -> bloco da abraçadeira)  | M3x12, 2x (cunha solar -> caixa) | M3x12 + porca M3, 2x (alojamento LED/PIR)
  M3x12 + porca M3, 2x (braço do espelho -> parede da caixa)
  Insertos de latão M3 (rosca a quente, 4,0 x 5 mm), 8x OPCIONAL: nos 4 pinos da caixa e nos 4 furos do bloco (evita desgaste do PETG).
  Comprar: espelho convexo acrílico Ø180 mm (flecha ~10 mm) | painel solar ~3 W / 6 V (ESTIMATIVA 170x130x3 mm: confirmar) | e-ink 7,5" Waveshare + driver."""


def exportar_stl(pecas, pasta):
    linhas = []
    for nome, m in pecas.items():
        m.export(pasta / f"{nome}.stl")
        ok = m.is_watertight and m.is_winding_consistent and m.volume > 0
        ext = m.extents
        cabe = bool((ext <= p.IMPRESSORA_MAX).all())
        assert ok, f"{nome}: malha nao estanque"
        assert cabe, f"{nome}: {ext.round(1)} excede {p.IMPRESSORA_MAX} mm (Bambu)"
        linhas.append((nome, ext, m.volume / 1000))
    return linhas


def _tempo(v, nome):
    h = v / CM3_H * 1.15
    g = v * DENS.get(nome, 1.27) * 0.85
    return f"~{int(h)} h {int(round((h % 1) * 60)):02d} min, ~{g:.0f} g"


def leia_me(stl, laser, pasta):
    t = ["FABRICACAO - Zonari (Maker Lab). Gerado por cad/gerar.py; NAO editar a mao.", ""]
    t += [f"Poste: Ø{p.POSTE_D:.0f} mm (circunferencia {p.POSTE_CIRC:.0f} mm; PADRAO = estimativa, faixa suportada Ø{p.POSTE_D_MIN:.0f}-{p.POSTE_D_MAX:.0f}) | placa {p.PLACA_L:.0f}x{p.PLACA_A:.0f}x{p.PLACA_E:.0f} mm", ""]
    t += ["IMPRESSAO 3D (impressao_3d/*.stl) - FDM Bambu Lab (cubo max 250 mm), 0,2 mm. Todas estanques (watertight), ja na orientacao de impressao.",
          f"Folga de encaixe: {p.FOLGA} mm. Tempo = ESTIMATIVA por volume (+-40%); peso idem.", ""]
    tot = 0.0
    for n, e, v in stl:
        mat, enc, sup = INFO[n]
        tot += v / CM3_H * 1.15
        t += [f"  {n}: {e[0]:.1f} x {e[1]:.1f} x {e[2]:.1f} mm | {v:.0f} cm3 | {_tempo(v, n)}",
              f"      material: {mat} | {enc} | {sup}"]
    t += [f"  Total aproximado: {tot:.1f} h de impressao.", ""]
    t += [f"Abracadeira: furo da luva dimensionado para Ø{p.POSTE_D_MAX:.0f}; o calco de TPU compensa o poste menor (espessura {p.CALCO_E:.1f} mm para Ø{p.POSTE_D:.0f}; ~20 mm em Ø{p.POSTE_D_MIN:.0f}; 0 em Ø{p.POSTE_D_MAX:.0f}).",
          "Medido o poste real: ajustar POSTE_CIRC em parametros.py e rodar gerar.py (o calco se recalcula).", ""]
    t += ["LASER (laser/*.dxf e *.svg) - chapa MDF ou acrilico " + f"{p.LASER_E} mm, area util {p.CHAPA_MAX[0]:.0f}x{p.CHAPA_MAX[1]:.0f} mm.",
          "Convencao: VERMELHO = CORTE (DXF layer CORTE cor 1; SVG stroke #ff0000)",
          "           PRETO    = GRAVACAO (DXF layer GRAVACAO cor 7; SVG fill #000000). No DXF a gravacao sao contornos: preencher (fill) no software.",
          "Unidades mm. Ordem: gravar primeiro, cortar depois. Texto convertido em curvas (sem fonte).",
          f"espelho_disco: disco de acrilico espelhado Ø{p.ESP_D:.0f} mm (corte) + marca central (gravacao).", ""]
    for n, d in laser.items():
        ob = []
        if d["girou"]:
            ob.append("girada 90 graus para caber")
        if d["escala"] < 1:
            ob.append(f"ESCALA {d['escala']:.3f} (nao cabia na chapa)")
        t.append(f"  {n:28s} {d['w']:6.1f} x {d['h']:6.1f} mm  {'; '.join(ob)}")
    t += ["", PARAFUSOS, "",
          "Montagem: pilha da frente: caixa (placa-suporte com rebaixo do e-ink + janela + passagem do cabo flat) > painel_frontal_tela (laser, 3 mm; simula a tela) > moldura_display; 4 pinos M3 prendem tudo.",
          f"E-ink: rebaixo {p.EINK_PCB_L + 2 * p.FOLGA:.1f} x {p.EINK_PCB_A + 2 * p.FOLGA:.1f} mm x {p.EINK_REB} mm de fundo na placa-suporte; janela passante {p.EINK_JANELA[0]:.0f}x{p.EINK_JANELA[1]:.0f}; slot do cabo flat {p.CABO_FLAT[0]:.0f}x{p.CABO_FLAT[1]:.0f} mm na borda de baixo. Na versao final o e-ink entra no rebaixo no lugar do painel de laser.",
          f"Sol: cunha inclinada {p.SOL_ANG:.0f} graus (latitude de SP), face para o norte; painel ~3 W / 6 V ({p.SOL_C:.0f}x{p.SOL_L:.0f}x{p.SOL_E:.0f} mm, ESTIMATIVA: confirmar com o painel comprado) colado no bolsao.",
          f"Espelho: Ø{p.ESP_D:.0f} mm, aro inclinado {p.ESP_PITCH:.0f} graus PARA BAIXO e girado {p.ESP_YAW:.0f} graus para fora do poste: quem espera sob o modulo (olhos ~1,6 m) enxerga a calcada atras/esquina.",
          "Producao: policarbonato anti-impacto, instalar acima de 2,2 m, parafuso antifurto."]
    (pasta / "LEIA-ME.txt").write_text(chr(10).join(t) + chr(10), encoding="utf-8")
