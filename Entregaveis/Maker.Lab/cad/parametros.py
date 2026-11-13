"""UNICO lugar com as medidas (mm). Troque so as linhas marcadas PADRAO/ESTIMATIVA e rode `python gerar.py`.
Eixos: Z = vertical (cima), +X = face frontal do totem (lado do passageiro, com folha e icones), Y = lateral (largura), origem no eixo do totem, z=0 no piso."""
import math

# ---------------- MEDIDAS DE CAMPO: TOTEM RETANGULAR OCO (trocar estas) ----------------
TOTEM_L = 240.0           # ESTIMATIVA: largura da face frontal; foto 2026-11-12, confianca media-baixa (230-260): MEDIR COM TRENA
TOTEM_P = 90.0            # ESTIMATIVA: profundidade; foto 2026-11-12 + lata 473 ml (O66) em 2 fotos (85-90 mm), confianca media-alta
TOTEM_A = 2400.0          # ESTIMATIVA: altura; fotos 2,3-2,5 m, dono: "no maximo 2,5 m". Topo reto e aberto, chumbado no piso (sem flange)
TOTEM_PAREDE = 2.0        # PADRAO: espessura da parede do perfil (desconhecida)
TOTEM_L_MIN, TOTEM_L_MAX = 220.0, 260.0   # faixa de largura suportada pelo sanduiche de chapas
TOTEM_P_MIN, TOTEM_P_MAX = 80.0, 100.0    # faixa de profundidade suportada
# Face frontal (ESTIMATIVA, fotos 2026-11-12): folha de horarios (papel), icone cadeirante (quadrado azul), icone onibus (circulo laranja)
FOLHA_Z0, FOLHA_Z1 = 1350.0, 1850.0       # folha de horarios, centro ~1,6 m (nem todo totem tem; aqui sempre preservada)
FOLHA_L = 180.0                           # PADRAO: largura da folha
CAD_C, CAD_LADO = 1970.0, 120.0           # icone cadeirante: centro z e lado do quadrado (base 1,91 m)
BUS_C, BUS_D = 2200.0, 180.0              # icone onibus: centro z e diametro do circulo (topo 2,29 m)
ZONA_FRONTAL = (FOLHA_Z0, BUS_C + BUS_D / 2 + 10.0)   # zona PROIBIDA a qualquer peca na face frontal (folha + icones): 1,35 a 2,30 m
ICONE_E = 1.0             # relevo dos icones/folha na face (render)


# ---------------- FABRICACAO / FOLGAS ----------------
FOLGA = 0.3               # folga de encaixe para impressao 3D FDM (mm)
LASER_E = 3.0             # espessura da chapa MDF/acrilico do prototipo
CHAPA_MAX = (400.0, 300.0)  # area util do laser (mm)
IMPRESSORA_MAX = 250.0    # Bambu Lab: cubo maximo por peca (mm)
M3_FURO = 3.5             # furo passante M3
M3_PILOTO = 2.8           # furo piloto M3 auto-atarraxante em PLA/PETG
M3_ROSCA = 3.0            # diametro nominal do parafuso M3
M3_PORCA_H, M3_ARRUELA_E = 2.4, 0.5   # porca M3 (DIN 934) e arruela M3 (DIN 125)

# ---------------- FIXACAO NO TOTEM [DECIDIDO 2026-11-12]: SANDUICHE DE CHAPAS a laser + barras roscadas M6 (nao fura o totem) ----------------
# Duas chapas (frente/tras) um pouco mais largas que o totem; as barras passam pelos LADOS da secao e prensam o totem. Tira de EVA 2 mm na face interna.
PLACA_W = 300.0           # largura das chapas (limite da mesa do laser 400 x 300: giram 90 graus)
PLACA_H = 400.0           # altura das chapas da unidade de leitura
EVA_E = 2.0               # tira de EVA/borracha antiderrapante (comprada) entre chapa e totem
M6_FURO = 6.5             # furo passante da barra roscada M6
BARRA_D, BARRA_L = 6.0, 130.0   # barra roscada M6 cortada a 130 mm (4 por unidade)
BARRA_Y = TOTEM_L_MAX / 2 + 10.0   # barras a +-140 mm: FORA da secao maxima (+-130) com 7 mm de folga na borda da barra
ARRUELA_E, PORCA_E = 1.6, 5.0       # arruela larga M6 (Ø18) e porca M6
M3_PORCA_BAIXA = 1.8      # porca M3 baixa (DIN 439): cabe na folga de EVA_E entre chapa traseira e totem
PAD_FUROS = ((25.0, 30.0), (-25.0, -30.0), (25.0, -30.0), (-25.0, 30.0))  # (Y,Z) M3 da caixa_display na chapa traseira, relativos ao centro da caixa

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

# ---------------- PLACA DE ROTA [DECIDIDO 2026-11-12]: MDF 3 mm gravado a laser (chapa frontal do sanduiche); substitui a folha de papel (descasca) ----------------
PLACA_Z0 = FOLHA_Z0       # base da placa na face frontal (zona da antiga folha): 1350 a 1750
PLACA_Z1 = PLACA_Z0 + PLACA_H
BARRA_Z_LEIT = (PLACA_Z0 + 50.0, PLACA_Z1 - 50.0)   # 2 alturas das barras (mundo)
PONTO_NOME = "R. CARDOSO DE ALMEIDA, N° 414"   # cabecalho da folha real (foto 2026-11-12)
LINHAS_PONTO = (("175P/10", "ANA ROSA"), ("875A/10", "PERDIZES"), ("875P/10", "METRÔ ANA ROSA"), ("975A/10", "METRÔ ANA ROSA"))   # lidas da foto da folha (gerada em 14/05/2026)

# ---------------- Layout vertical (mm do chao) ----------------
# LEITURA [DECIDIDO 2026-11-12]: sanduiche na FACE TRASEIRA/frontal em z PLACA_Z0..PLACA_Z1; a chapa_traseira carrega a caixa (centro da tela a Z_TELA_C).
# SUPERIOR ("chapeu"): chapa horizontal (chapeu_topo) sobre o topo do totem + 2 chapas verticais curtas (frente/tras) ate VERT_Z0, em U invertido.
Z_TELA_C = 1500.0         # centro da tela e-ink (~1,50 m). PADRAO: ajustar apos medir pessoa/cadeirante
XF_LEIT = TOTEM_P / 2 + EVA_E + LASER_E     # face de tras da caixa de leitura (local: +X = para fora do totem)
CAP_E = LASER_E           # chapeu_topo (laser) apoiado no topo do totem
VERT_H = 90.0             # altura das chapas verticais do topo
VERT_Z0 = TOTEM_A - VERT_H                  # 2310: acima do topo do circulo do onibus (2290)
BARRA_Z_SUP = (VERT_Z0 + 25.0, VERT_Z0 + 65.0)
CAP_X0, CAP_X1 = -62.0, 110.0               # chapeu: costas ate a frente (a frente avanca sobre o LED/PIR)
CAP_Y = TOTEM_L_MAX + 10.0                  # cobre a largura maxima
XF_SUP = -EL_P / 2        # face de tras da caixa de eletronica (caixa centrada sobre o topo do totem)
XL_LED = 80.0             # centro em X do alojamento LED/PIR, pendurado sob a aba do chapeu (fora do totem)
ESP_DZ = 20.0             # braco do espelho no alto da parede da caixa (espelho mais alto)
ESP_RO = ESPELHO_D / 2 + FOLGA + ESP_ARO_PAREDE
ESP_ZMENOS = ESP_RO * math.cos(math.radians(ESP_PITCH)) + ESP_ARO_PROF / 2 * math.sin(math.radians(ESP_PITCH)) + 1.0 - ESP_DZ   # aro abaixo do centro da caixa
Z_SUP_C = TOTEM_A + CAP_E + EL_A / 2        # centro da caixa eletronica (sobre o chapeu)
Z_SUP0 = Z_SUP_C - max(ESP_ZMENOS, EL_A / 2 + CAP_E + LED_A)   # ponto mais baixo da unidade superior
Z_SUP_TOPO = Z_SUP_C + EL_A / 2 + SOL_ZB

# ---------------- Eletroduto metalico entre as unidades (so render/cota): FACE TRASEIRA, ao lado da caixa de leitura ----------------
CONDUITE_D = 20.0
CONDUITE_Y = -(CX_L / 2 + CONDUITE_D / 2 + 6.0)                          # lado -Y (a caixa de leitura, girada, tem o prensa-cabo desse lado)
CONDUITE_X = -(TOTEM_P / 2 + EVA_E + LASER_E + CX_P + 25.0)   # atras da chapa traseira + caixa de leitura

# ---------------- Verificacoes (falham alto: nada de peca que nao encaixa) ----------------
assert EINK_PCB_L + 2 * FOLGA < CX_L - 2 * CX_E and EINK_PCB_A + 2 * FOLGA < CX_A - 2 * CX_E, "e-ink nao cabe na caixa"
assert TOTEM_L_MIN <= TOTEM_L <= TOTEM_L_MAX and TOTEM_P_MIN <= TOTEM_P <= TOTEM_P_MAX, "totem fora da faixa suportada: ajustar TOTEM_*_MIN/MAX"
assert BARRA_Y - M6_FURO / 2 - 1.0 > TOTEM_L_MAX / 2, "barra dentro da secao maxima"
assert BARRA_Y + M6_FURO / 2 + 5.0 <= PLACA_W / 2, "furo da barra a menos de 5 mm da borda da chapa"
_L_MIN = TOTEM_P_MAX + 2 * EVA_E + 2 * LASER_E + 2 * (ARRUELA_E + PORCA_E)
assert _L_MIN + 3.0 <= BARRA_L <= _L_MIN + 25.0, f"barra de {BARRA_L:.0f} mm incompativel com P ate {TOTEM_P_MAX:.0f} (precisa {_L_MIN:.0f} a {_L_MIN + 25:.0f})"
assert PLACA_W <= CHAPA_MAX[1] and PLACA_H <= CHAPA_MAX[0] and CAP_Y <= CHAPA_MAX[1] and CAP_X1 - CAP_X0 <= CHAPA_MAX[0], "chapa fora da mesa do laser"
assert PLACA_Z1 <= FOLHA_Z1 and PLACA_Z0 >= FOLHA_Z0, "placa de rota fora da zona da folha"
assert Z_TELA_C - CX_A / 2 >= PLACA_Z0 and Z_TELA_C + CX_A / 2 <= PLACA_Z1, "caixa de leitura fora da chapa traseira"
assert VERT_Z0 >= ZONA_FRONTAL[1], "chapa vertical do topo invade a zona dos icones"
assert Z_SUP0 >= ZONA_FRONTAL[1] + 40.0, "unidade superior perto demais dos icones"
assert 2 * (ESPELHO_D / 2 + FOLGA + ESP_ARO_PAREDE) < IMPRESSORA_MAX, "moldura do espelho > 250 mm"
assert EINK_JANELA[0] < EINK_PCB_L and EINK_JANELA[1] < EINK_PCB_A, "janela do e-ink maior que o modulo"
assert SOL_C + 2 * SOL_MARG <= IMPRESSORA_MAX and SOL_L + 2 * SOL_MARG <= IMPRESSORA_MAX
assert SOL_BOSS_Y <= EL_L / 2 - 12, "parafusos da cunha fora da caixa eletronica"
assert MOLD_BORDA >= 5.0 and 2 * (CX_L / 2 + FOLGA + MOLD_BORDA) < IMPRESSORA_MAX

# ---------------- MAQUETE 1:10 [DECIDIDO 2026-11-12]: e o que vai ao laboratorio (substitui o kit minimo em tamanho real) ----------------
ESCALA_MAQUETE = 0.1                     # tudo (medidas e espacamentos) a 1:10
MAQUETE_CORTE_Z0, MAQUETE_CORTE_Z1 = 100.0, 1300.0   # trecho do totem REMOVIDO (mm reais): 0,10 a 1,30 m; sobra um toco de 0,10 m e a base
CHAPA_MAQUETE_E = 1.5                    # espessura das chapas da maquete (mm; o mais fino disponivel: acrilico/MDF/papelao)
PINO_D_M, FURO_PINO_M = 1.0, 1.2         # pino = arame/clipe de O1 mm (substitui a barra M6); furo O1,2
MAQ_PLACA_W = 32.0                       # chapa da maquete alargada (real 30): furo a +-14 mm fica a 1,4 mm da borda (>= 1 mm)
MAQ_BASE = (60.0, 40.0, 3.0)             # base/sapata plana (mm da maquete)
MAQ_DETALHE_MIN = 0.8                    # detalhe minimo impresso (2 perimetros com bico 0,4)
MAQ_CAMADA = 0.12                        # camada sugerida (mm)
MAQ_TEXTO_MIN = 1.5                      # altura minima (em) do texto gravado na maquete
MAQ_PINO_L = 15.0                        # comprimento do pino (mm da maquete)
MAQ_CM3_H = 15.0                         # vazao media a 0,12 mm (cm3/h) para estimar tempo
assert MAQ_PLACA_W / 2 - (BARRA_Y * ESCALA_MAQUETE + FURO_PINO_M / 2) >= 1.0, "furo do pino a menos de 1 mm da borda da chapa da maquete"
assert BARRA_Y * ESCALA_MAQUETE - FURO_PINO_M / 2 >= TOTEM_L_MAX * ESCALA_MAQUETE / 2, "furo do pino dentro da secao maxima (escala da maquete)"
