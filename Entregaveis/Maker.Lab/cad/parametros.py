"""UNICO lugar com as medidas (mm). Troque so as linhas marcadas PADRAO e rode `python gerar.py`.
Eixos: Z = eixo do poste (cima), +X = frente (lado do passageiro), Y = lateral."""
import math

# ---------------- MEDIDAS DE CAMPO (trocar estas) ----------------
PLACA_L = 300.0           # PADRAO: substituir pela medida de campo (largura da placa SPTrans)
PLACA_A = 400.0           # PADRAO: substituir pela medida de campo (altura da placa)
POSTE_CIRC = 534.0        # PADRAO: substituir pela medida de campo (circunferencia; 534 mm = Ø170, estimativa da pesquisa, faixa 150-190)
PLACA_E = 2.0             # PADRAO: substituir pela medida de campo (espessura da chapa de aluminio)
ALTURA_INSTALACAO = 2300.0  # PADRAO: substituir pela medida de campo (base da placa SPTrans ao chao)


def circ_para_diam(circ):
    """Circunferencia (fita metrica em volta do poste) -> diametro; poste assumido circular."""
    return circ / math.pi


POSTE_D = circ_para_diam(POSTE_CIRC)
POSTE_R = POSTE_D / 2
POSTE_D_MIN, POSTE_D_MAX = 150.0, 190.0   # faixa suportada pela mesma abracadeira (calco de TPU/EPDM compensa a diferenca)

# ---------------- ORIGINAL: fixacao da placa ----------------
PLACA_AFAST = 15.0        # PADRAO: poste -> face de tras da placa (calco da fixacao metalica)
FITA_L = 20.0             # PADRAO: largura da fita de aco da fixacao original
FITA_E = 1.5              # PADRAO: espessura da fita
FITA_RECUO = 60.0         # PADRAO: borda da placa ate o centro de cada fita
CALCO_Y = 30.0            # PADRAO: largura do calco entre poste e placa

# ---------------- FABRICACAO / FOLGAS ----------------
FOLGA = 0.3               # folga de encaixe para impressao 3D FDM (mm)
LASER_E = 3.0             # espessura da chapa MDF/acrilico do prototipo
CHAPA_MAX = (400.0, 300.0)  # area util do laser (mm)
IMPRESSORA_MAX = 250.0    # Bambu Lab: cubo maximo por peca (mm)
M3_FURO = 3.5             # furo passante M3
M3_PILOTO = 2.8           # furo piloto M3 auto-atarraxante em PLA/PETG
M3_ROSCA = 3.0            # diametro nominal do parafuso M3
M3_PORCA_H, M3_ARRUELA_E = 2.4, 0.5   # porca M3 (DIN 934) e arruela M3 (DIN 125)
M5_FURO = 5.5             # furo passante M5 (abracadeira)
M5_PORCA_AF = 8.0         # porca M5 sextavada, chave (across flats)

# ---------------- REDESIGN: abracadeira bipartida ----------------
COLAR_E = 8.0             # parede radial
COLAR_ALT = 100.0         # altura da luva
COLAR_FOLGA = 0.5         # folga no furo para o poste (+ borracha EPDM no real)
COLAR_GAP = 1.0           # vao entre metades (garante aperto)
COLAR_FURO_R = POSTE_D_MAX / 2 + COLAR_FOLGA   # furo da luva dimensionado para o poste MAIOR (Ø190)
CALCO_APERTO = 1.0        # interferencia radial do calco no poste (TPU comprime; da o aperto)
CALCO_RE = COLAR_FURO_R - 0.2                  # raio externo do calco (folga de montagem)
CALCO_E = CALCO_RE - (POSTE_R - CALCO_APERTO)  # espessura radial: 0 mm a Ø190 ... ~20 mm a Ø150
CALCO_ALT = 96.0          # altura do calco (luva 100 mm)
ORELHA_L = 18.0           # largura da orelha do parafuso (Y)
ORELHA_E = 10.0           # espessura da orelha (X) por metade
PAD_L = 70.0              # largura do bloco plano onde a caixa encosta
PAD_E = 6.0               # bloco alem da luva
X_FACE = COLAR_FURO_R + COLAR_E + PAD_E   # face plana frontal onde a caixa se fixa
PAD_FUROS = ((25.0, 30.0), (-25.0, -30.0), (25.0, -30.0), (-25.0, 30.0))  # (Y,Z) pilotos M3 no bloco

# ---------------- REDESIGN: caixa do display ----------------
CX_L, CX_A, CX_P = 200.0, 140.0, 40.0   # largura(Y), altura(Z), profundidade(X) externas
CX_E = 3.2                # parede (reforcada: unidade de leitura fica ao alcance das maos)
PINO_R = 4.0              # raio do pino de parafuso dos cantos
PINO_DY, PINO_DZ = 92.0, 62.0           # posicao dos 4 pinos (+-Y, +-Z)
EINK_VIS_L, EINK_VIS_A = 163.2, 97.92   # area visivel e-ink 7,5" (Waveshare)
EINK_PCB_L, EINK_PCB_A = 170.2, 111.2   # modulo e-ink externo
MOLD_E = 2.0              # espessura do piso da moldura (frente); fina = impressao rapida
MOLD_BORDA = 6.0          # PADRAO: parede lateral da moldura em volta do rebaixo do painel (visivel)
MOLD_LABIO = 1.0          # quanto o aro da moldura passa por tras do painel (cobre a emenda com a caixa)
MOLD_ALIVIO = (4.0, 6.0, 6.0)   # recortes de alivio no piso: margem da borda do rebaixo, moldura em volta da janela, raio em volta de cada furo M3
MOLD_CH = 1.5             # chanfro da borda frontal
M3_ESC_D = 6.6            # escareado 90 graus na face da moldura (cabeca M3 ISO 10642: dk 6,0 a 6,72); fundo = (M3_ESC_D - M3_FURO) / 2
M3_ESC_PROF = (M3_ESC_D - M3_FURO) / 2
PARAFUSO_L = 10.0         # kit minimo: M3x10 escareado + arruela + porca (piso + painel + arruela + porca = 7,9 mm)
KERF_LASER = 0.15         # PADRAO: kerf tipico CO2 40-60 W em 3 mm; REDUZ o painel e alarga os furos. Medir com o quadrado de 20 mm do teste
KERF_FAIXA = (0.10, 0.20) # faixa de kerf tolerada pela verificacao de encaixe
FOLGA_LADO = (0.2, 0.4)   # folga aceitavel painel-rebaixo por lado (mm)
TOL_COAXIAL = 0.05        # tolerancia de alinhamento furo do painel x furo da moldura (mm)
FURO_FDM_ENC = 0.1        # encolhimento tipico do diametro de furo impresso (mm)
LASER_DIST_MIN = 1.0      # distancia minima entre linha de corte (furo/contorno) e gravacao
TESTE_CANTO = (36.0, 20.0)   # peca de teste: canto (+Y,+Z) do painel com este tamanho (Y x Z), com o furo M3 real
EINK_PLACA_E = 5.0        # placa-suporte do e-ink dentro da caixa
EINK_RECUO = 2.0          # face da placa-suporte recuada em relacao ao rebordo da caixa
EINK_REB = 1.6            # profundidade do rebaixo (vidro do e-ink ~1,2 mm + folga)
EINK_JANELA = (150.0, 90.0)   # abertura passante atras do rebaixo (alivio / ventilacao)
CABO_FLAT = (26.0, 6.0)   # passagem do cabo flat FPC (Y, Z), na borda de baixo do rebaixo
PRENSA_D = 12.0           # prensa-cabo (furo) na parede lateral +Y: entrada do cabo vindo do eletroduto

# ---------------- REDESIGN: painel solar ----------------
SOL_ANG = 23.0            # graus; ~ latitude de Sao Paulo (23,5 S), voltado ao norte
SOL_C, SOL_L, SOL_E = 130.0, 170.0, 3.0   # ESTIMATIVA: confirmar com o painel comprado (3 W 6 V): 130 na rampa, 170 de largura, 3 de espessura
SOL_MARG = 8.0            # moldura da cunha em volta do painel
SOL_HF = 12.0             # altura da cunha na borda frontal
SOL_TETO = 6.0            # espessura do teto da cunha
SOL_PAREDE = 3.0
SOL_BOSS_X, SOL_BOSS_Y = 20.0, 45.0   # parafusos cunha<->caixa eletronica (X a partir da face de tras, +-Y)
SOL_X1 = (SOL_C + 2 * SOL_MARG) * math.cos(math.radians(SOL_ANG))              # profundidade da cunha (X)
SOL_ZB = SOL_HF + SOL_X1 * math.tan(math.radians(SOL_ANG))                       # altura da borda de tras da cunha

# ---------------- REDESIGN: LED + PIR ----------------
LED_L, LED_P, LED_A = 70.0, 40.0, 28.0   # alojamento (Y,X,Z)
LED_PAREDE = 2.4
LED_FLANGE_E = 3.0
LED_ABA = 10.0            # aba de fixacao alem do corpo
PIR_D = 23.0              # domo PIR HC-SR501
PIR_Y = -10.0
LED_D = 5.2               # LED 5 mm
LED_Y = 22.0

# ---------------- REDESIGN: espelho convexo ----------------
ESP_LADO = -1             # lado da caixa (-1 = -Y, +1 = +Y)
ESPELHO_D = 180.0         # PADRAO: diametro do espelho convexo (disco acrilico espelhado)
ESP_D = ESPELHO_D
ESP_FLECHA = 10.0          # altura da calota
ESP_DISCO_E = 2.0
ESP_ARO_PAREDE = 7.0      # parede radial do aro
ESP_ARO_PROF = 12.0       # profundidade do aro
ESP_SEDE = 9.0            # profundidade do assento (a partir de tras)
ESP_BRACO_L, ESP_BRACO_S = 60.0, 12.0   # comprimento e secao do braco (longo: aro Ø180 nao encosta na abracadeira)
ESP_BASE_E = 4.0          # placa de base encostada na parede da caixa
ESP_YAW = 25.0            # graus, aponta para fora (ver quem vem da esquina)
ESP_PITCH = 18.0          # graus, inclinado para BAIXO: quem espera sob o modulo (~1,7 m) ve a calcada atras/esquina
ESP_FUROS = ((20.0, 15.0), (20.0, -15.0))   # (X a partir da face de tras, Z) parafusos do braco

# ---------------- REDESIGN: caixa de eletronica (unidade superior) ----------------
EL_L, EL_A, EL_P = 120.0, 90.0, 45.0     # PARAMETRICA: largura(Y), altura(Z), profundidade(X) externas (ESP32 + controlador solar + 18650)
EL_PINO_DY, EL_PINO_DZ = 45.0, 28.0      # 4 pinos M3 da tampa
EL_TAMPA_E = LASER_E                     # tampa a laser (acrilico 3 mm; producao: policarbonato)

# ---------------- Eletroduto metalico entre as unidades (so render/cota) ----------------
CONDUITE_D = 20.0
CONDUITE_Y = COLAR_FURO_R + COLAR_E + ORELHA_L + CONDUITE_D / 2 + 8.0   # ao lado das orelhas das abracadeiras (+Y)

# ---------------- Layout vertical (mm do chao): ORDEM = tela (1,50 m) < placa SPTrans < unidade superior ----------------
Z_TELA_C = 1500.0         # centro da tela e-ink = altura dos olhos (PADRAO: ajustar apos medir pessoa/cadeirante)
Z_PLACA0 = ALTURA_INSTALACAO
Z_PLACA1 = Z_PLACA0 + PLACA_A
Z_FOLGA_PLACA_SUP = 40.0  # vao entre topo da placa e o ponto mais baixo da unidade superior (o espelho)
Z_SUP0 = Z_PLACA1 + Z_FOLGA_PLACA_SUP     # ponto mais baixo da unidade superior
ESP_RO = ESPELHO_D / 2 + FOLGA + ESP_ARO_PAREDE
ESP_ZMENOS = ESP_RO * math.cos(math.radians(ESP_PITCH)) + ESP_ARO_PROF / 2 * math.sin(math.radians(ESP_PITCH)) + 1.0   # aro abaixo do centro da caixa
Z_SUP_C = Z_SUP0 + max(ESP_ZMENOS, EL_A / 2 + LED_A)   # centro da caixa eletronica
Z_SUP_TOPO = Z_SUP_C + EL_A / 2 + SOL_ZB
POSTE_Z0 = Z_TELA_C - 250.0               # poste desenhado como trecho (corte); z=0 fora do corte
POSTE_Z1 = Z_SUP_TOPO + 100.0
PLACA_X0 = POSTE_R + PLACA_AFAST     # face de tras da placa

# ---------------- Verificacoes (falham alto: nada de peca que nao encaixa) ----------------
assert EINK_PCB_L + 2 * FOLGA < CX_L - 2 * CX_E and EINK_PCB_A + 2 * FOLGA < CX_A - 2 * CX_E, "e-ink nao cabe na caixa"
assert POSTE_D_MIN <= POSTE_D <= POSTE_D_MAX, "poste fora da faixa 150-190: ajustar POSTE_D_MIN/MAX e a luva"
assert 2 * (COLAR_FURO_R + COLAR_E + ORELHA_L) < IMPRESSORA_MAX, "abracadeira > 250 mm"
assert 2 * (ESPELHO_D / 2 + FOLGA + ESP_ARO_PAREDE) < IMPRESSORA_MAX, "moldura do espelho > 250 mm"
assert EINK_JANELA[0] < EINK_PCB_L and EINK_JANELA[1] < EINK_PCB_A, "janela do e-ink maior que o modulo"
assert SOL_C + 2 * SOL_MARG <= IMPRESSORA_MAX and SOL_L + 2 * SOL_MARG <= IMPRESSORA_MAX
assert SOL_BOSS_Y <= EL_L / 2 - 12, "parafusos da cunha fora da caixa eletronica"
assert EL_L >= PAD_L + 2 * 12 and EL_A >= 2 * 30 + 20, "caixa eletronica menor que o bloco da abracadeira"
assert Z_SUP0 >= 2400.0, "unidade superior abaixo de 2,4 m (alcance de vandalismo)"
assert Z_TELA_C + CX_A / 2 + 300.0 <= Z_PLACA0, "tela colide/encosta na placa SPTrans: ajustar Z_TELA_C ou ALTURA_INSTALACAO"
assert MOLD_BORDA >= 5.0 and 2 * (CX_L / 2 + FOLGA + MOLD_BORDA) < IMPRESSORA_MAX
