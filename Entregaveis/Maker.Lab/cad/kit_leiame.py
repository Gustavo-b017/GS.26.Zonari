"""Texto do fabricacao/kit_minimo/LEIA-ME.txt (pacote para o laboratorio). Parametros de maquina = PONTO DE PARTIDA, nao verdade."""
import parametros as p
from exportar import fmt_tempo, gramas, horas, laser_min

FERRAGENS = (f"4x parafuso M3x{p.PARAFUSO_L:.0f} cabeca ESCAREADA 90 graus (ISO 10642 / DIN 7991), inox ou aco",
             "4x porca M3 sextavada (DIN 934)", "4x arruela M3 (DIN 125, Ø7 mm, 0,5 mm)",
             "Reserva: +2 de cada. Ferramentas: chave Phillips/Allen M3 e alicate de bico (segurar a porca).")


# PONTO DE PARTIDA (nome, gravacao vel, gravacao potencia, corte vel, corte potencia, passadas); usado tambem pela folha de fabricacao
LASER = (("MDF 3 mm", "250-300 mm/s", "12-18%", "15-20 mm/s", "70-80%", "1 passada (2 se nao soltar)"),
         ("Acrilico 3 mm", "300 mm/s", "10-14%", "10-12 mm/s", "60-70%", "1 passada"))
PETG = "PETG: bico 0,4 | camada 0,2 | 3 paredes | 15% gyroid | 240 C bico / 70 C mesa"
PLA = "PLA (alternativo): 210 C / 60 C, mesmo fatiamento"


def texto(s3, lz, lt, lp):
    """s3: nome -> (extents, volume cm3) dos STL; lz/lp: metricas do painel e da placa de rota; lt: metricas do teste a laser; retorna o texto."""
    em, vm = s3["moldura_display"]
    et, vt = s3["teste_encaixe"]
    t = ["KIT MINIMO - Zonari (Maker Lab): 2 pecas a laser (painel + placa de rota) + 1 peca impressa. Gerado por cad/gerar.py; NAO editar a mao.",
         "Parametros de maquina abaixo sao PONTO DE PARTIDA (cada maquina/material varia): confirmar no teste antes das pecas reais.", "",
         "ORDEM", "  1) Imprimir teste_encaixe.stl (~%s) e cortar teste_encaixe.dxf/.svg (~%.0f min) NA MESMA chapa que vai usar." % (fmt_tempo(horas(vt, "teste_encaixe")), laser_min(lt)),
         "  2) Medir o quadrado de 20 mm (kerf) e conferir o canto do painel no canto da moldura de teste (secao ENCAIXE).",
         "  3) Ajustar se preciso (secao AJUSTES), so entao fabricar painel_frontal_tela, placa_rota e moldura_display.",
         "  4) Montar e fotografar (secao FOTOS).", "",
         "ARQUIVOS",
         "  painel_frontal_tela.dxf/.svg   chapa 3 mm, 200 x 140 mm: corte + gravacao da tela simulada",
         f"  placa_rota.dxf/.svg            chapa 3 mm (MDF), {lp['w']:.0f} x {lp['h']:.0f} mm: corte + gravacao (icone, nome do ponto, linhas). Substitui a folha de papel da face frontal do totem",
         f"  moldura_display.stl/.3mf       {em[0]:.1f} x {em[1]:.1f} x {em[2]:.1f} mm, {vm:.0f} cm3 (STL e 3MF identicos; 3MF abre direto no Bambu Studio)",
         f"  teste_encaixe.stl              canto da moldura {et[0]:.0f} x {et[1]:.0f} x {et[2]:.1f} mm",
         "  teste_encaixe.dxf/.svg         canto do painel + 3 linhas de gravacao + quadrado de 20 mm (kerf)",
         "  Convencao laser: VERMELHO = CORTE (DXF layer CORTE; SVG stroke #ff0000); PRETO = GRAVACAO (layer GRAVACAO; SVG fill #000000).",
         "  No DXF a gravacao sao contornos fechados: preencher no software com regra PAR/IMPAR (even-odd), senao o texto vira bloco chapado. mm.", "",
         "LASER CO2 40-60 W, chapa 3 mm (PONTO DE PARTIDA; area util 400 x 300 mm; gravar PRIMEIRO, cortar depois, sem mexer a chapa)",
         *[f"  {n}   gravacao raster: {gv}, {gp} | corte: {cv}, {cp}, {ps}" for n, gv, gp, cv, cp, ps in LASER],
         "  (acrilico: cast, com a pelicula de protecao mantida)",
         "  Gravacao raster 254-318 dpi (0,08-0,1 mm), bidirecional; air assist ligado; foco na face da chapa; testar a gravacao e o corte primeiro no teste_encaixe.",
         f"  Painel: corte {lz['corte_mm']:.0f} mm, gravacao {lz['grav_mm2']:.0f} mm2, ~{laser_min(lz):.0f} min (ESTIMATIVA).",
         f"  Placa de rota: {lp['w']:.0f} x {lp['h']:.0f} mm (girada 90 graus para caber na mesa: {'sim' if lp['girou'] else 'nao'}), corte {lp['corte_mm']:.0f} mm, gravacao {lp['grav_mm2']:.0f} mm2, ~{laser_min(lp):.0f} min (ESTIMATIVA).", "",
         f"IMPRESSAO 3D (PONTO DE PARTIDA) - {PETG}",
         f"  {PLA}. Orientacao: PISO FRONTAL NA MESA (aro para cima), sem suporte, sem brim; ja vem orientada no STL/3MF.",
         f"  moldura_display: ~{fmt_tempo(horas(vm, 'moldura_display'))}, ~{gramas(vm, 'moldura_display'):.0f} g (ESTIMATIVA +-40%). teste_encaixe: ~{fmt_tempo(horas(vt, 'teste_encaixe'))}, ~{gramas(vt, 'teste_encaixe'):.0f} g.",
         "  Se faltar tempo: camada 0,28 mm e 2 paredes (~-30%). Confirmar que a primeira camada ficou lisa (o escareado dos furos fica contra a mesa).", "",
         "FERRAGENS (so as 2 pecas, sem caixa) - lista exata"] + ["  " + f for f in FERRAGENS] + ["",
         "PLACA DE ROTA (fora do prototipo da tela; e a chapa FRONTAL do sanduiche, fixacao no totem SEM furar)",
         f"  {p.PLACA_W:.0f} x {p.PLACA_H:.0f} mm, 4 furos M6 a +-{p.BARRA_Y:.0f} mm do eixo (FORA da secao maxima do totem, {p.TOTEM_L_MAX:.0f} mm). Barras roscadas M6x{p.BARRA_L:.0f} (comprar) passam pelos lados do totem e prensam a placa contra a chapa traseira (nao incluida no kit).",
         f"  Face de dentro: 2 tiras de EVA/borracha antiderrapante {p.EVA_E:.0f} mm (comprar). Posicao: z {p.PLACA_Z0:.0f} a {p.PLACA_Z1:.0f} mm na face frontal (zona da antiga folha); icones acima ficam livres.", "",
         "FIXACAO (estrategia unica)",
         f"  O painel assenta no rebaixo ({p.CX_L + 2 * p.FOLGA:.1f} x {p.CX_A + 2 * p.FOLGA:.1f} mm, profundidade {p.LASER_E + p.FOLGA + p.MOLD_LABIO:.1f} mm) atras do piso da moldura. Parafuso entra PELA FRENTE:",
         f"  cabeca escareada (escareado Ø{p.M3_ESC_D} mm a 90 graus no piso de {p.MOLD_E:.0f} mm, cabeca fica rente) -> furo Ø{p.M3_FURO} da moldura -> furo Ø{p.M3_FURO} do painel -> arruela -> porca M3 por tras.",
         f"  Pilha {p.MOLD_E + p.LASER_E + p.M3_ARRUELA_E + p.M3_PORCA_H:.1f} mm; o M3x{p.PARAFUSO_L:.0f} deixa ~{p.PARAFUSO_L - (p.MOLD_E + p.LASER_E + p.M3_ARRUELA_E + p.M3_PORCA_H):.1f} mm de rosca. Furos nos 4 cantos: +-{p.PINO_DY:.0f} x +-{p.PINO_DZ:.0f} mm do centro.",
         "  Montagem: encaixar o painel no rebaixo, entrar com os 4 parafusos SEM apertar, depois apertar em cruz so ate firmar (MDF amassa, acrilico trinca: nao forcar).",
         "  Na versao de producao (caixa_display) os mesmos 4 furos recebem M3x16 nos pinos da caixa; no kit sozinho nao ha caixa.", "",
         "ENCAIXE E KERF (peca de teste)",
         f"  Kerf: cortar o quadrado de 20 mm, medir com paquimetro; kerf = 20 - medido (esperado ~{p.KERF_LASER} mm; 0,10-0,20 e normal). O painel real fica {p.KERF_LASER} mm menor que o desenhado.",
         f"  Folga projetada por lado: {p.FOLGA} mm (+{p.KERF_LASER / 2:.3f} mm do kerf). Aceitavel 0,2-0,4: o painel deve entrar sem forcar e sem balancar.",
         "  Conferir: painel de teste entra no canto da moldura de teste; o parafuso M3 passa pelos dois furos; a cabeca escareada fica rente; as 3 linhas gravadas (0,2/0,5/1,0 mm) aparecem.", "",
         "AJUSTES (em cad/parametros.py; depois rodar `cd cad && .venv/Scripts/python.exe gerar.py`)",
         "  Painel nao entra / aperta: aumentar FOLGA (rebaixo = painel + 2*FOLGA). Ex.: sobrou apertado 0,15 mm -> FOLGA = 0.4. Folga em MDF pode ser maior (inchaco).",
         "  Painel balanca (folga > 0,5 mm por lado): reduzir FOLGA para 0.25 ou 0.2.",
         "  Parafuso nao passa no furo impresso: aumentar M3_FURO (3.5 -> 3.6; vale para painel e moldura). Cabeca fica alta/baixa: M3_ESC_D (6.6).",
         "  Janela ou aro com medida diferente: conferir a compensacao de impressao (shrink) no fatiador antes de mexer no CAD. KERF_LASER so alimenta a verificacao.", "",
         "FOTOS (salvar em campo/prototipo/ com estes nomes exatos)",
         "  laser.jpg           painel cortado/gravado ainda na chapa ou na bancada, com o laser ou o quadrado de kerf ao lado",
         "  impressao_3d.jpg    moldura impressa (de preferencia ainda na mesa ou com a regua) por tras e pela frente",
         "  montado.jpg         painel + moldura montados, de frente, tela gravada visivel pela janela",
         "  (opcional) no_poste.jpg  prototipo junto ao totem/ponto real (nome de arquivo mantido)", ""]
    return "\n".join(t) + "\n"
