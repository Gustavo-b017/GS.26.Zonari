# Módulo solar para ponto de ônibus de bairro

## 1. Resumo e mapa da rubrica

**Cidadão afetado e problema.** Quem espera ônibus em ponto de bairro de São Paulo que só tem a placa da SPTrans presa no poste: sem previsão de chegada, sem luz e sem ver quem se aproxima por trás. Idosos, pessoas com baixa visão, cadeirantes e mulheres que esperam à noite são os mais afetados (seção 2).

**Solução.** Duas unidades fixadas ao poste existente, sem obra civil, ligadas por cabo em eletroduto metálico. A **unidade superior** (a partir de 2,74 m, fora do alcance de vandalismo) leva painel solar a 23°, caixa de eletrônica e bateria, LED com sensor de presença e espelho convexo de Ø180 mm. A **unidade de leitura** (centro da tela a ~1,50 m) leva só o e-ink de 7,5" com a previsão do próximo ônibus (API Olho Vivo, SPTrans). A solução é passiva: sem app, sem QR code.

**Evidência.** CAD do original e do redesign (seções 3 e 4), kit mínimo de fabricação com 1 peça a laser e 1 impressa em 3D (seções 5 e 6), antes e depois com ODS (seção 7) e publicação no MakerWorld (seção 8). O módulo é a parte física do Zonari, app de mapa de risco por hexágono H3 para quem anda a pé em SP.

**Mapa da rubrica para as seções deste PDF**

| Etapa | Critério da rubrica (pontos) | O que o enunciado pede | Seção | Pág. |
| --- | --- | --- | --- | --- |
| 01 e 02 Escolher, observar e medir | Diagnóstico do original (2,0) | Fotos no local, medidas em croqui, quem é afetado | 2. Diagnóstico do original | 3 |
| 03 Modelar o original | Modelo do original (2,0) | CAD simplificado ao que importa | 3. Modelo do original em CAD | 6 |
| 04 Redesenhar | Modelo do redesign (3,0) | Versão melhorada em CAD, lado a lado com o original | 4. Modelo do redesign em CAD, lado a lado | 7 |
| 05 Fabricar | Peças fabricadas (3,0) | 1 peça a laser e 1 em 3D, arquivos e fotos | 5. Peças fabricadas: arquivos; 6. Peças fabricadas: fotos | 10 e 12 |
| 06 Comparar e publicar | Antes e depois e ODS (2,0) | O que falhava, o que mudou, ganho, ODS | 7. Antes e depois e ODS | 13 |
| 06 Comparar e publicar | Publicação no MakerWorld (1,5) | Título, descrição, fotos, arquivos, crédito da peça baixada, link no PDF | 8. Publicação no MakerWorld | 14 |
| Entrega | Organização do PDF (0,5) | Seções do enunciado e links clicáveis | Este mapa, sumário e seção 11 | 18 |
| Bônus | Peça baixada integrada (+0,5) | Função real no projeto, creditada com link | 8. Publicação no MakerWorld (crédito) | 14 |

Apoio ao redesign: Apêndice A (energia, seção 9), Apêndice B (CAPEX e OPEX, seção 10) e Apêndice C (especificação de fabricação).

**Links**

- Pasta com CAD, arquivos de fabricação, fotos e textos: https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab
- Kit mínimo de fabricação: [fabricacao/kit_minimo](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/kit_minimo)
- MakerWorld: LINK PENDENTE
- MVP do Zonari: https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net
- Repositório: https://github.com/Gustavo-b017/GS.26.Zonari

## 2. Etapas 01 e 02: Diagnóstico do original

Fotos no local, medidas em croqui e quem é afetado (rubrica Diagnóstico).

![Foto de campo 1: o ponto de ônibus de longe (de dia)](../campo/ponto_longe.jpg)

![Foto de campo 2: a placa de perto, com régua ou trena à vista](../campo/placa_perto.jpg)

![Foto de campo 3: a fixação da placa no poste](../campo/fixacao_poste.jpg)

![Croqui cotado do original (gerado do CAD; medidas em mm, valores PADRAO até a medição de campo)](../renders/cotas_original.png)


### 1. Objeto escolhido

O objeto é o **ponto de ônibus de bairro da SPTrans que só tem a placa/totem de identificação presa no poste**: sem abrigo, sem luz própria e sem informação de quando o ônibus chega. O conjunto real é uma chapa metálica fixada com fitas ou abraçadeiras em um poste (concreto, metálico ou madeira, conforme a concessionária de energia). O GeoSampa descreve a parada como espaço demarcado por totem ou cobertura (fonte: base GeoSampa "Pontos de ônibus", https://metadados.geosampa.prefeitura.sp.gov.br/geonetwork/srv/api/records/6f855861-ad76-4905-b3e4-93203ed05b2c).

### 2. Qual é a falha

1. **Sem informação de chegada.** A informação existe online (app/site Olho Vivo, http://olhovivo.sptrans.com.br/), mas não no poste. Quem não tem celular, plano de dados ou bateria não tem como saber.
2. **Sem luz própria e sem visibilidade.** A pessoa espera no escuro, sem ver quem se aproxima por trás ou pela esquina.
3. **Sem abrigo.** Sol e chuva. O programa municipal de 2 mil novos abrigos (maio/2026) é a resposta oficial, mas não cita previsão de chegada (fonte: https://diariodotransporte.com.br/2026/05/22/cidade-de-sao-paulo-tera-dois-mil-abrigos-de-onibus-onde-nao-havia-cobertura/).
4. **Painel de previsão é piloto.** O "Itinerário Digital" tem painéis com previsão em tempo real em 12 pontos (2025; dados Cittamobi/SPTrans, GPS a cada 30 s). Não foi encontrada expansão planejada (fontes: https://prefeitura.sp.gov.br/web/obras/w/itiner%C3%A1rio-digital-leva-inova%C3%A7%C3%A3o-e-acessibilidade-%C3%A0s-paradas-de-%C3%B4nibus-de-s%C3%A3o-paulo e https://diariodotransporte.com.br/2025/11/20/sptrans-mostra-na-arena-antp-como-a-virada-digital-deve-reorganizar-o-transporte-por-onibus-em-sao-paulo/).
5. **Não há dado público de quantos pontos têm só placa, nem de iluminação por ponto.** Não foi encontrado número oficial atualizado (a licitação de 2020 previa 4,8 mil abrigos e 500 totens para mais de 4 mil endereços de parada; https://diariodotransporte.com.br/2020/07/28/sptrans-abre-licitacao-para-instalacao-e-reforma-de-pontos-e-abrigos-de-onibus/).

### 3. Quem é afetado

| Perfil | O que sofre | Dado (fonte) |
| --- | --- | --- |
| Quem espera ônibus em SP | Espera longa e sem previsão | Espera média de 24 min em 2024, 3 min a mais que em 2023; 27 min na zona leste (Rede Nossa São Paulo, Viver em SP 2024; relatório: https://nossasaopaulo.org.br/wp-content/uploads/2019/01/Viver-em-SP-2024_Mobilidade_resumida.pdf; número lido em notícia, confirmar no PDF) |
| Mulheres | Assédio e violência no deslocamento | 97% já sofreram assédio em transporte (2019, 1.081 mulheres; amostra não probabilística, patrocinada por empresa de aplicativo; https://agenciabrasil.ebc.com.br/direitos-humanos/noticia/2019-06/pesquisa-mostra-que-97-das-mulheres-sofreram-assedio-em-transporte). Pesquisa de 2024 (mais de 4 mil mulheres): 71% relatam violência ao se deslocar; entre as vítimas, 45% dizem que foi no ônibus (resumo em https://pt.org.br/transporte-ameaca-de-assalto-estupro-sequestro-e-importunacao-assustam-brasileiras/; confirmar no relatório original) |
| Trabalhadores de turno | Esperam à noite/madrugada sem previsão | ESTIMATIVA: principal público do painel |
| Idosos e pessoas com deficiência | Sem abrigo nem informação legível | Abrigos novos são a resposta oficial (fonte acima) |
| Quem não tem smartphone ou dados | Dependem da informação física | Percentual em SP: não encontrado |
| Moradores de periferia | Espera maior, menos cobertura | 27 min na zona leste (fonte acima); cobertura de abrigo/painel por bairro: não encontrada |

Limite dos dados: não há índice de crime por ponto de ônibus publicado pela SSP. Esse cruzamento é o que o Zonari faz (BOs + relatos por hexágono H3).

### 4. Contexto visual (Street View)

O diagnóstico não envolve visita noturna nem entrevistas. A situação noturna é inferida dos dados públicos acima e do Street View de paradas de bairro (busca: https://www.google.com/maps/search/ponto+de+onibus+sao+paulo; referências adicionais em `pesquisa/referencias_visuais.md`). Cada print de Street View usado deve citar o endereço e a data da imagem. **Foto de campo de dia: pendente (ver 'Fotos de campo' abaixo).**

### 5. Fotos de campo (dia) e medidas (croqui)

As três fotos (ponto de longe, placa de perto, fixação no poste) e o croqui cotado estão no início desta seção do relatório; nomes de arquivo em `campo/LEIA-ME.md`.

| Medida | Valor usado no CAD hoje | Situação |
| --- | --- | --- |
| Largura da placa (`PLACA_L`) | valor padrão em `cad/parametros.py` | medida de campo pendente |
| Altura da placa (`PLACA_A`) | valor padrão | medida de campo pendente |
| Circunferência do poste (`POSTE_CIRC`) | valor padrão (diâmetro estimado 150-190 mm a 2 m; tabela NBR 8451 não extraída) | medida de campo pendente |
| Espessura da chapa (`PLACA_E`) | valor padrão | medida de campo pendente |
| Altura de instalação da placa (`ALTURA_INSTALACAO`) | valor padrão | medida de campo pendente |
| Altura da unidade superior (espelho no ponto mais baixo) | 2.740 mm ou mais | requisito do projeto (decisão), não é norma |
| Altura do centro da tela (unidade de leitura) | ~1.500 mm | valor de projeto (ESTIMATIVA; faixa da NBR 9050 não confirmada) |

As medidas da placa SPTrans não são públicas (o manual DV.02.001 é confidencial; ver `pesquisa/dimensoes.md`). Por isso a medida em campo, com trena e croqui, faz parte do entregável. O croqui cotado do original é gerado em `renders/cotas_original.png`.


## 3. Etapa 03: Modelo do original em CAD

O original foi simplificado ao que importa para o problema: um poste cilíndrico (D170 mm, estimativa; faixa suportada D150 a D190) e a chapa da placa (300 x 400 x 2 mm, estimativa) presa a ele na altura de 2.300 a 2.700 mm. O modelo é paramétrico (`cad/parametros.py`): ao medir o ponto, troca-se o valor e o CAD, os renders e os arquivos de fabricação se regeneram. As medidas ainda são as do padrão, até a visita de campo (seção 2).

![Modelo do original em CAD](../renders/original.png)

## 4. Etapa 04: Modelo do redesign em CAD, lado a lado com o original

A imagem abaixo põe o original (esquerda) e o redesign (direita) na mesma escala.

![Original (esquerda) e redesign (direita) lado a lado](../renders/lado_a_lado.png)

![Modelo do redesign em CAD](../renders/redesign.png)

![Croqui cotado do redesign (alturas em mm)](../renders/cotas_redesign.png)

![Vista explodida do redesign](../renders/explodida.png)


[DECIDIDO 2026-11-11] O redesign são **duas unidades presas ao mesmo poste**, ligadas por cabo em eletroduto metálico:

- **Unidade superior** (a partir de 2,74 m; o espelho é o ponto mais baixo): painel solar, caixa de eletrônica e bateria, LED com PIR e espelho convexo. Fora do alcance de vandalismo.
- **Unidade de leitura** (centro da tela a ~1,50 m): só o e-ink de 7,5" em caixa reforçada, sem bateria nem eletrônica exposta. Motivo: leitura confortável para todos, inclusive baixa visão, idosos e cadeirantes.

### 1. Componentes

| Unidade | Componente | Função | Spec |
| --- | --- | --- | --- |
| Superior | Painel solar | Energia sem tomada | ~3 W / 6 V, inclinado 23° (latitude de SP), voltado ao norte |
| Superior | Caixa de eletrônica e bateria | Abriga ESP32, controlador solar e bateria | ESP32, controlador solar CN3791 MPPT 6 V (o TP4056 não aceita painel de 6 V; ver `energia.md`), 1-2 células 18650 |
| Superior | LED + sensor PIR | Luz só quando há gente | LED ~1 W; PIR HC-SR501 |
| Superior | Espelho convexo | Ver quem vem por trás/esquina | Ø180 mm, inclinado 18° para baixo, 25° de giro |
| Leitura | Display e-ink | Previsão do próximo ônibus | 7,5" 800x480 (área visível 163 x 98 mm); dados da API Olho Vivo (SPTrans) |
| Leitura | Caixa reforçada | Protege o e-ink | Janela de policarbonato 6 mm (produção), parafusos antifurto, abraçadeira própria |
| Ambas | Abraçadeira bipartida + calço | Fixa no poste sem obra | PETG impresso em 3D; calço em TPU compensa a diferença de diâmetro do poste; parafuso antifurto na produção |
| Entre as duas | Cabo em eletroduto metálico | Leva dados e energia ao e-ink | Eletroduto metálico contra corte e vandalismo |

O CAD paramétrico (`cad/`) gera as peças de fabricação e os renders do original e do redesign.

### 2. Decisões de projeto

- **Por que passivo (sem app, sem QR, sem campanha).** Foi descartada a placa de poste com QR code: é frágil, exige conscientização do usuário e o QR adesivo malicioso (quishing) é um vetor de golpe. A informação fica no poste, sem exigir celular.
- **Por que no poste existente.** O poste e a placa já estão em todo ponto. Prender o módulo nele evita obra civil, licença de calçada e prazo de licitação de abrigo.
- **Por que duas unidades.** Painel, bateria, LED e espelho precisam estar altos (a partir de 2,74 m: valor de projeto, não de norma) para ficar fora do alcance de vandalismo e ver por cima de quem está na calçada. Já o display, para leitura confortável, fica com o centro a ~1,50 m (ESTIMATIVA de projeto; a faixa exata da NBR 9050:2020 não foi confirmada, então o texto não cita norma). Separar resolve as duas coisas: a unidade de leitura baixa não guarda bateria nem eletrônica, só a tela atrás de policarbonato de 6 mm (produção) com parafusos antifurto, e quem tem baixa visão, é idoso ou cadeirante lê sem olhar para cima. Com uma única caixa e a tela no alto, a leitura exigiria olhar para cima.
- **Por que e-ink.** Consome só na atualização, é legível sob sol direto e não tem backlight que atraia vandalismo ou ofusque. É o tipo de display usado em pilotos solares de pontos de ônibus em outras cidades (Sydney, Filadélfia/SEPTA, Dubai; links em `pesquisa/referencias_visuais.md`; fontes de fornecedor e imprensa setorial).
- **Por que 23°.** Latitude de SP (cerca de 23,5° S). Inclinação igual à latitude maximiza a geração anual de painel fixo voltado ao norte (CRESESB/SunData; slides de curso da USP citam 23° como ótimo para SP). Ajuda também a escorrer chuva e poeira.
- **Por que PIR para a luz.** A luz fica apagada quase toda a noite (economia de energia) e acende quando alguém chega.
- **Por que espelho.** O passageiro fica de frente para a rua e de costas para a calçada. O espelho convexo dá campo de visão amplo de quem se aproxima.
- **Como a segurança melhora (lógica).** Quem sabe que o ônibus chega em 12 min espera em local seguro e sai na hora: o tempo exposto cai. A conta está em `antes_depois.md`. Não há medição de campo do efeito: é argumento, não resultado.

### 3. Antivandalismo e materiais: produção x protótipo

| Item | Produção | Protótipo |
| --- | --- | --- |
| Carcaça e frente | Policarbonato compacto anti-impacto 3 mm | PETG impresso em 3D (calço em TPU) |
| Janela da unidade de leitura | Policarbonato 6 mm | Painel frontal em MDF ou acrílico 3 mm (corte a laser) |
| Display | e-ink real com ESP32 | Simulado, gravado a laser no painel frontal (funcional é upgrade opcional) |
| Espelho | Espelho de segurança convexo Ø180 mm | Disco de acrílico espelhado |
| Parafusos | Antifurto (snake-eye/pino) | M3 e M5 comuns |
| Altura | Unidade superior a partir de 2,74 m; centro da tela a ~1,50 m | Modelo/protótipo em bancada; não instalado em via pública |

### 4. Alternativas descartadas

| Alternativa | Por que foi descartada |
| --- | --- |
| Placa de poste com QR code | Frágil; exige conscientização; QR adesivo malicioso (quishing); depende de celular e dados |
| Luminária de pedestre | CAPEX alto, exige obra e rede elétrica |
| Abrigo novo completo | A prefeitura já executa 2 mil abrigos (2026); obra civil, licitação, concessionária; não cabe em protótipo |
| Painel comercial de previsão | Só 12 pontos piloto em SP; preço não encontrado |
| App ou QR para a previsão | Reintroduz o problema do QR e exige celular |

O que é fabricado (kit mínimo: `painel_frontal_tela` e `moldura_display`) está na seção 5 do relatório.


## 5. Etapa 05: Peças fabricadas, arquivos de fabricação

[DECIDIDO 2026-11-11] **Kit mínimo:** `painel_frontal_tela` (corte e gravação a laser) e `moldura_display` (impressão 3D). Montadas, formam o protótipo da unidade de leitura e cumprem a exigência de 1 peça a laser e 1 em 3D. O CAD completo (10 STL e 5 peças de laser, já contando as do kit e o teste de encaixe; ~128 h de impressão no total, estimativa) fica como material opcional. Pasta do kit no GitHub: [fabricacao/kit_minimo](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/kit_minimo).

![Render do kit mínimo (painel frontal a laser + moldura impressa)](../renders/kit_minimo.png)

### 5.1 Procedimento de fabricação

1. **Teste de encaixe primeiro.** Imprimir e cortar a peça de teste (`kit_minimo/teste_encaixe.stl` e `teste_encaixe.dxf/.svg`) antes das peças reais. Ela serve para validar o encaixe do painel na moldura sem gastar a peça real (detalhes em `kit_minimo/LEIA-ME.txt`).
2. **Medir e ajustar.** Com paquímetro, conferir se o painel de 3 mm assenta no rebaixo com folga de 0,3 mm por lado. Se apertar ou folgar, ajustar a folga em `cad/parametros.py` e regenerar.
3. **Peças reais.** Cortar `painel_frontal_tela` (gravar primeiro, cortar depois) e imprimir `moldura_display`. Parâmetros de laser e de impressão estão em `kit_minimo/LEIA-ME.txt`.
4. **Montagem com 4x M3x10 escareado + arruela + porca** nos furos alinhados (Ø3,5) do painel e da moldura, escareado 90° (detalhes: `kit_minimo/LEIA-ME.txt`).
5. **Fotos** do corte, da moldura impressa e do conjunto montado, salvas em `campo/prototipo/` (nomes em `campo/LEIA-ME.md`).

Para levar ao laboratório: [fabricacao/folha_fabricacao.pdf](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/folha_fabricacao.pdf), 1 página com as duas peças, materiais e parâmetros.

### 5.2 Arquivos (DXF/SVG e STL)

| Pasta (link) | Arquivos |
| --- | --- |
| [kit_minimo/](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/kit_minimo) (fabricar primeiro) | LEIA-ME.txt (5 KB); moldura_display.3mf (13 KB); moldura_display.stl (60 KB); painel_frontal_tela.dxf (50 KB); painel_frontal_tela.svg (15 KB); teste_encaixe.dxf (19 KB); teste_encaixe.stl (16 KB); teste_encaixe.svg (1 KB) |
| [folha_fabricacao.pdf](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/folha_fabricacao.pdf) | 1 página para o laboratório |
| [impressao_3d/](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/impressao_3d) (CAD completo, STL) | abracadeira_frente.stl (72 KB); abracadeira_tras.stl (57 KB); alojamento_led_pir.stl (27 KB); caixa_display.stl (102 KB); caixa_eletronica.stl (111 KB); calco_poste.stl (13 KB); moldura_display.stl (60 KB); moldura_espelho.stl (50 KB); suporte_solar_inclinado.stl (32 KB); teste_encaixe.stl (16 KB) |
| [laser/](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/laser) (CAD completo, DXF e SVG) | espelho_disco.dxf (18 KB); espelho_disco.svg (1 KB); painel_frontal_tela.dxf (50 KB); painel_frontal_tela.svg (15 KB); placa_parada_redesenhada.dxf (52 KB); placa_parada_redesenhada.svg (19 KB); tampa_eletronica.dxf (19 KB); tampa_eletronica.svg (1 KB); teste_encaixe.dxf (19 KB); teste_encaixe.svg (1 KB) |

### 5.3 Tempos e massas (estimativas do CAD)

Fonte: `fabricacao/LEIA-ME.txt`, texto integral no Apêndice C. Tempo e massa são estimativa por volume, com erro de cerca de 40%. As peças do kit mínimo levam "(kit)".

| Peça | Processo | Dimensões (mm) | Tempo e massa (estimativa) |
| --- | --- | --- | --- |
| painel_frontal_tela (kit) | laser | 200.0 x 140.0 | ~9 min |
| teste_encaixe (kit) | laser | 61.0 x 20.0 | ~5 min |
| moldura_display (kit) | impressão 3D | 152.6 x 212.6 x 6.3 | ~1 h 38 min, ~42 g |
| teste_encaixe (kit) | impressão 3D | 26.8 x 42.8 x 6.3 | ~0 h 08 min, ~4 g |
| tampa_eletronica | laser | 120.0 x 90.0 | ~6 min |
| placa_parada_redesenhada | laser | 400.0 x 300.0 | ~31 min |
| espelho_disco | laser | 180.0 x 180.0 | ~7 min |
| caixa_display | impressão 3D | 140.0 x 200.0 x 40.0 | ~9 h 30 min, ~244 g |
| caixa_eletronica | impressão 3D | 90.0 x 120.0 x 45.0 | ~4 h 02 min, ~103 g |
| suporte_solar_inclinado | impressão 3D | 134.4 x 186.0 x 69.0 | ~4 h 51 min, ~114 g |
| alojamento_led_pir | impressão 3D | 40.0 x 90.0 x 28.0 | ~0 h 58 min, ~23 g |
| moldura_espelho | impressão 3D | 109.1 x 188.8 x 240.4 | ~3 h 15 min, ~76 g |
| abracadeira_frente | impressão 3D | 109.0 x 243.0 x 100.0 | ~14 h 19 min, ~368 g |
| abracadeira_tras | impressão 3D | 103.0 x 243.0 x 100.0 | ~11 h 55 min, ~306 g |
| calco_poste | impressão 3D | 94.8 x 190.6 x 96.0 | ~12 h 47 min, ~313 g |

### 5.4 Pranchas das peças

![Prancha de peças (laser)](_prancha_laser.png)

![Prancha de peças (3d)](_prancha_3d.png)

## 6. Etapa 05: Peças fabricadas, fotos do protótipo

![Foto do protótipo 1: painel frontal cortado e gravado a laser (tela simulada)](../campo/prototipo/laser.jpg)

![Foto do protótipo 2: moldura do display impressa em 3D](../campo/prototipo/impressao_3d.jpg)

![Foto do protótipo 3: unidade de leitura montada (painel frontal + moldura)](../campo/prototipo/montado.jpg)

![Foto do protótipo 4 (opcional): unidade de leitura no poste ou em bancada, ao lado do original](../campo/prototipo/no_poste.jpg)

## 7. Etapa 06: Antes e depois e ODS


### 1. Tabela antes x depois

| Critério | Antes (placa no poste) | Depois (módulo no poste) |
| --- | --- | --- |
| Informação | Nenhuma de chegada; só a identificação da parada | Próximos ônibus e minutos de espera no e-ink (API Olho Vivo); sem dado, mostra "sem dados" com a hora da última atualização |
| Iluminação | Sem luz própria; depende de poste de rua | LED com sensor de presença, alimentado por painel solar |
| Visibilidade de trás/esquina | Passageiro de costas para a calçada, sem ver quem chega | Espelho convexo Ø180 mm voltado para fora (unidade superior) |
| Altura de leitura | Não se aplica (sem tela) | Tela com centro a ~1,50 m em unidade própria, legível para baixa visão, idosos e cadeirantes (altura ESTIMATIVA de projeto) |
| Tempo exposto (estimativa) | Espera inteira no ponto (média SP 24 min, zona leste 27 min) | Menos tempo no ponto: a pessoa chega perto da hora do ônibus (conta abaixo) |
| Energia | Não usa | Autônomo: painel solar de ~3 W, controlador CN3791 e bateria na unidade superior (`energia.md`) |
| Obra necessária | Nenhuma | Nenhuma obra civil: duas abraçadeiras no poste existente, ligadas por cabo em eletroduto; instalação em horas |
| Exige celular/app/QR | Para saber a chegada, sim (app Olho Vivo) | Não: informação passiva |

### 2. A conta do tempo exposto (ESTIMATIVA, não é medição)

- Antes: sem previsão, a pessoa chega ao ponto e espera o tempo médio de 24 min (Rede Nossa São Paulo, 2024; zona leste 27 min).
- Depois, cenário favorável: a pessoa vê a previsão ao chegar, espera em um lugar mais seguro por perto (loja aberta, esquina movimentada) e fica no ponto só os últimos 3 min (suposição). Redução: 24 - 3 = 21 min (-88%). Vale só para quem tem um lugar melhor onde esperar.
- Depois, cenário conservador: a previsão aparece só depois que a pessoa já está no ponto e ela não tem onde esperar. Redução de tempo: 0 min. O ganho é de informação, não de tempo.
- O efeito real exige medição de campo, que este trabalho não fez. A faixa para a banca é de 0 a ~21 min por viagem.
- A exposição ao risco não cai a zero: a luz com PIR e o espelho atuam durante o tempo que a pessoa ainda fica no ponto.

### 3. ODS e metas

| ODS | Meta | Como o projeto contribui |
| --- | --- | --- |
| 11 Cidades e comunidades sustentáveis | 11.2 (acesso a transporte seguro, acessível e sustentável, com atenção a mulheres, idosos e pessoas com deficiência) | Informação de chegada e luz em ponto sem abrigo; atende quem não tem celular |
| 11 | 11.7 (espaços públicos seguros e inclusivos, em particular para mulheres, crianças, idosos e pessoas com deficiência) | Luz sob demanda e visibilidade de quem se aproxima no espaço de espera |
| 7 Energia limpa e acessível | 7.2 (aumentar a participação de energias renováveis) | Funciona só com energia solar, sem ligação à rede |
| 16 Paz, justiça e instituições eficazes | 16.1 (reduzir significativamente todas as formas de violência) | Menos tempo exposto e mais visibilidade do entorno reduzem a oportunidade de violência no ponto (argumento; sem medição) |
| 5 Igualdade de gênero | 5.2 (eliminar a violência contra mulheres e meninas nas esferas pública e privada) | O público mais exposto ao assédio e à violência no deslocamento é feminino (dados em `diagnostico.md`) |

Relação com o ODS já declarado do Zonari (ODS 11.7 e 9): o módulo estende 11.7 do digital (mapa de atenção) para o físico (objeto no espaço público).

### 4. Ligação com o Zonari

- **Tipo:** [PROPOSTO] ligação opcional, por dado (sem evento em tempo real). Origem: hexágonos H3 de maior nível de atenção no Zonari (BOs da SSP-SP + relatos de moradores). Destino: lista de pontos de ônibus sem abrigo (base GeoSampa de pontos).
- **Uso:** priorizar **onde instalar primeiro**. Cruzar os hexágonos de maior atenção com os pontos sem abrigo dá a lista de instalação para prefeitura/SPTrans, com argumento baseado em dado.
- **Sem a ligação:** o módulo funciona sozinho em qualquer ponto (informação, luz, espelho). Sem o Zonari, a prioridade é decidida por outro critério.
- **Dependências:** base de pontos (GeoSampa; ver `pesquisa/referencias_visuais.md`) e o código da parada (`cp`) para a API Olho Vivo (`pesquisa/olho_vivo.md`).
- **Estado:** não implementada no app. É proposta de uso dos dados, não funcionalidade existente.


## 8. Etapa 06: Publicação no MakerWorld

Link da publicação: LINK PENDENTE

| Item da rubrica | Onde está | Estado |
| --- | --- | --- |
| Título (até 60 caracteres) | `textos/makerworld.md` | texto pronto para colar |
| Descrição (PT e EN) | `textos/makerworld.md` | texto pronto para colar |
| Fotos reais do protótipo | `campo/prototipo/` | depende da fabricação (seção 6) |
| Arquivos (kit mínimo primeiro) | `fabricacao/kit_minimo/` e demais pastas (seção 5.2) | prontos no repositório |
| Crédito da peça baixada | `textos/makerworld.md` | pendente: autor e licença a verificar no navegador |
| Link no PDF | `campo/makerworld_link.txt` | pendente até a publicação |

Rascunho completo (título, descrição, tags, arquivos, instruções de impressão e corte, crédito e passo a passo): https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/textos/makerworld.md. Candidatos a peça baixada (bônus): https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/pesquisa/makerworld_bonus.md.

**Peça baixada (bônus):** nenhuma está integrada hoje. O crédito definitivo (nome da peça, autor, link, licença e função no módulo) entra na publicação e neste PDF.

## 9. Apêndice A: Energia


Todos os valores de consumo são ESTIMATIVA de projeto (corrente típica de datasheet/uso do ESP32 e do e-ink; nenhuma medição em bancada). A irradiação de SP é ESTIMATIVA (a consulta ao SunData/CRESESB não foi concluída; conferir em https://cresesb.cepel.br/sundata/ com lat -23,55 e lon -46,63, plano inclinado 23°).

### 1. Premissas

| Premissa | Valor | Origem |
| --- | --- | --- |
| Ciclo de atualização | acorda a cada 60 s | `pesquisa/olho_vivo.md` (intervalo mínimo sugerido 30 s) |
| Conexão | Wi-Fi (cenário A) ou LTE (cenário B) | ver `capex.md` |
| Tensão média da bateria | 3,7 V | Li-ion 18650 |
| ESP32 + Wi-Fi + HTTPS por ciclo | ~3 s a ~150 mA | ESTIMATIVA |
| Atualização parcial do e-ink | ~1,5 s a ~35 mA | ESTIMATIVA (Waveshare 7,5") |
| Sono profundo (ESP32 + PIR + e-ink parado) | ~0,1 mA | ESTIMATIVA |
| LTE (SIM7600) por ciclo | ~5 s a ~250 mA + ~15 mA no resto do minuto | ESTIMATIVA |
| LED 1 W + driver | ~1,2 W | ESTIMATIVA (eficiência ~85%) |
| Horas de LED aceso por noite | 2 h (cenário base); 4 h (pessimista) | ESTIMATIVA: PIR acende ~30 s por chegada |
| Refresh completo do e-ink (anti-ghosting) | 1 por hora, ~4 s | ESTIMATIVA; desprezível (~1 mAh/dia) |
| Perdas do painel (temperatura, sujeira, carga) | 30% | ESTIMATIVA |

### 2. Consumo por dia

**Cenário A (Wi-Fi).** Por ciclo: 3 s x 150 mA = 450 mA·s; e-ink 1,5 s x 35 mA = 52 mA·s; sono 55,5 s x 0,1 mA = 6 mA·s. Total 508 mA·s = 0,141 mAh. Por dia: 1.440 ciclos x 0,141 = 203 mAh, ou 0,75 Wh a 3,7 V.

**Cenário B (LTE).** Por ciclo: 5 s x 250 mA = 1.250 mA·s; 55 s x 15 mA = 825 mA·s; e-ink e ESP32 ~60 mA·s. Total ~2.135 mA·s = 0,59 mAh. Por dia: ~855 mAh, ou ~3,2 Wh.

**LED:** 1,2 W x 2 h = 2,4 Wh (cenário base) ou 4,8 Wh (4 h).

| Cenário | Comunicação | LED | Total/dia |
| --- | --- | --- | --- |
| A, base | 0,75 Wh | 2,4 Wh | 3,2 Wh |
| B, base | 3,2 Wh | 2,4 Wh | 5,6 Wh |
| B, pessimista | 3,2 Wh | 4,8 Wh | 8,0 Wh |

### 3. Geração por dia (painel 3 W)

Energia = 3 W x HSP x 0,70 (perdas de 30%).

| Condição | HSP (h/dia) | Origem | Geração |
| --- | --- | --- | --- |
| Média anual | 4,3 | ESTIMATIVA, ordem de grandeza para SP a 23°; conferir no SunData | 9,0 Wh |
| Inverno (jun-jul) | 3,5 | ESTIMATIVA | 7,4 Wh |
| Dia nublado/chuvoso | 1,2 | ESTIMATIVA | 2,5 Wh |

### 4. Bateria e autonomia

Duas células 18650 em paralelo, capacidade real ~2.500 mAh cada (os anúncios dizem 3.000-3.800 mAh; a loja Usinainfo mediu 1.400 mAh em um modelo de 3.800 mAh, ver `capex.md`) = 5.000 mAh x 3,7 V = 18,5 Wh. Uso de 80% da capacidade = 14,8 Wh.

| Cenário | Sem sol nenhum | Sequência de dias nublados (déficit líquido/dia) |
| --- | --- | --- |
| A, base (3,2 Wh) | 4,6 dias | 3,2 - 2,5 = 0,7 Wh/dia: mais de 20 dias |
| B, base (5,6 Wh) | 2,6 dias | 5,6 - 2,5 = 3,1 Wh/dia: ~4,8 dias |
| B, pessimista (8,0 Wh) | 1,9 dia | 8,0 - 2,5 = 5,5 Wh/dia: ~2,7 dias |

### 5. Conclusão

- **Média e inverno:** 3 W basta nos cenários A e B base (geração 7,4-9,0 Wh contra 3,2-5,6 Wh). A margem no inverno do cenário B base é 1,3x, apertada.
- **Cenário A (Wi-Fi):** 3 W sobra, inclusive em dias nublados.
- **Cenário B (LTE) com LED por 4 h:** 3 W não basta (8,0 Wh contra 7,4 Wh no inverno). Recomendação para a produção com LTE: **painel de 5 W / 6 V (geração média 15 Wh, inverno 12 Wh, nublado 4,2 Wh) e 2 células 18650**, ou reduzir o LED (menos horas, 0,5 W) e atualizar a cada 120 s fora do horário de pico.
- O painel de 5 W (referência: 270 x 170 mm no Usinainfo, `capex.md`) é maior que a caixa do protótipo (200 mm de largura). Na produção a cunha solar precisa de beiral maior. O protótipo mantém ~3 W.
- Cuidado de eletrônica [DECIDIDO 2026-11-11]: o TP4056 aceita só 4,5-5,5 V de entrada, e um painel de 6 V em circuito aberto passa disso (daria para queimá-lo). Por isso o projeto usa **controlador solar para uma célula Li-ion: CN3791 MPPT 6 V** (alternativa: CN3065), no lugar do TP4056. O CN3791 carrega só 1 célula (ou 2 em paralelo, que contam como 1) e não serve para LiFePO4 nem para pacote em série. Fica na caixa da unidade superior (ver `redesign.md`).
- Esses números devem ser medidos em bancada com um multímetro (corrente média em sono, em atualização e com LED) antes de dimensionar a produção.


## 10. Apêndice B: CAPEX e OPEX


Consulta em 2026-11-11 em lojas brasileiras (WebSearch/WebFetch). FilipeFlop hoje redireciona para MakerHero (www.filipeflop.com responde 301 para www.makerhero.com). Páginas de busca da MakerHero e do Mercado Livre responderam 403 à leitura automática, e a Eletrogate e a Usinainfo só abriram por links de produto. Por isso vários itens ficam como ESTIMATIVA ou NÃO CONFIRMADO. Preço de loja muda; confirmar antes de comprar.

### 1. Itens com preço confirmado em loja brasileira

| Item | Spec | Preço | Link | Data |
| --- | --- | --- | --- | --- |
| ESP32 DevKit V1 | 30 pinos, USB-C, CP2102, WROOM-32D | R$ 68,17 (Pix) / R$ 71,76 (cartão) | https://www.usinainfo.com.br/esp32/esp32-wifi-e-bluetooth-com-usb-c-30-pinos-e-cp2102-9114.html | 2026-11-11 |
| Sensor PIR HC-SR501 | 3-7 m, 100° | R$ 12,48 (Pix) / R$ 13,14 (cartão) | https://www.usinainfo.com.br/sensor-de-movimento/sensor-pir-de-movimento-hc-sr501-100-3-a-7m-2634.html | 2026-11-11 |
| Bateria 18650 Li-ion | 3,7 V, anúncio 3.800 mAh (a própria loja mediu 1.400 mAh em um modelo; capacidade real incerta) | R$ 14,87 (Pix, flat-top) | https://www.usinainfo.com.br/baterias/bateria-18650-li-ion-recarregavel-37v-flat-top-azul-kit-com-2-unidades-8403.html | 2026-11-11 |
| Mini painel solar 6 V | 1,2 W / 210 mA, 73 x 133 mm (referência de preço; é menor que 3 W) | R$ 29,90 | https://www.eletrogate.com/mini-painel-solar-6v12w-200ma | 2026-11-11 |
| Mini painel solar 6 V | 1 W / 160 mA, 110 x 60 mm | R$ 31,90 | https://www.eletrogate.com/mini-painel-solar-fotovoltaico-6v-1w-160ma | 2026-11-11 |
| Espelho convexo 30 cm (referência de preço) | borracha, garagem | R$ 165,52 (Magalu) | https://www.magazineluiza.com.br/busca/convexo | 2026-11-11 |
| Espelho convexo 45 cm (referência de preço) | garagem/portaria | R$ 215,00 (MadeiraMadeira) | https://www.madeiramadeira.com.br/ferragens/sinalizacao/espelhos-de-seguranca/30 | 2026-11-11 |

### 2. Itens sem preço confirmado

| Item | Spec | Situação | Link de referência |
| --- | --- | --- | --- |
| Painel solar 3 W / 6 V | ~138 x 160 mm | NÃO CONFIRMADO em loja BR. ESTIMATIVA R$ 60-90 (faixa entre o 1,2 W de R$ 29,90 e painéis maiores). Opção de 5 W / 6 V, 270 x 170 mm no Usinainfo (linha "outlet", preço não exibido na página lida) | https://www.usinainfo.com.br/mini-painel-solar/mini-painel-solar-fotovoltaico-7v-1a-7w-6138.html |
| E-paper Waveshare 7,5" | 800x480, SPI, P&B | NÃO CONFIRMADO uma listagem única; anúncios do Mercado Livre variam de R$ 450 a R$ 750 conforme vendedor e cor (a versão vermelho/preto ~R$ 555). ESTIMATIVA R$ 450-750 | https://lista.mercadolivre.com.br/waveshare-eink |
| Espelho convexo Ø180 mm | segurança, convexo | NÃO ENCONTRADO anúncio de 18 cm. ESTIMATIVA R$ 100-120 por interpolação dos de 30 e 45 cm | https://lista.mercadolivre.com.br/espelho-de-p |
| LED de potência 1 W + driver | branco, 3,3 V | NÃO ENCONTRADO em Eletrogate/Usinainfo/MakerHero. ESTIMATIVA R$ 10 | n/d |
| Controlador solar CN3791 MPPT 6 V (Li-ion, 1 célula) | substitui o TP4056, que aceita só 4,5-5,5 V e não suporta painel de 6 V | NÃO ENCONTRADO preço em R$ (busca de 2026-11-11 só retornou lojas de outros países). ESTIMATIVA R$ 25-45 (módulo importado; conferir no Mercado Livre) | https://soldered.com/product/mppt-li-ion-cn3791-charger-board/ |
| Fiação, eletroduto metálico e conectores entre as duas unidades | cabo do e-ink até a caixa superior | ESTIMATIVA R$ 20-30 | n/d |
| Policarbonato compacto 3 mm (produção) | anti-impacto | R$ 187-220 por m2 (anúncios do Mercado Livre sem URL exata; `pesquisa/capex.md`) | https://lista.mercadolivre.com.br/ |
| Chapa MDF/acrílico 3 mm (laser) | 400 x 300 mm | ESTIMATIVA R$ 30 (usina de corte a laser cobra à parte) | n/d |
| Filamento PETG + TPU | ~3,20 kg com quantidades do `fabricacao/LEIA-ME.txt` (~128 h de impressão): PETG ~1,95 kg + TPU ~1,25 kg (calço 4x de ~313 g) | ESTIMATIVA R$ 320-480 (R$ 100-150/kg, mesmo preço do PETG aplicado ao TPU; TPU costuma ser mais caro, então pode estar subestimado) | n/d |
| Parafusos M3/M5, porcas, abraçadeira inox, parafuso antifurto | kit | ESTIMATIVA R$ 25 (protótipo); R$ 60 (produção, com antifurto) | n/d |
| Módulo LTE SIM7600 | Cat-4 | NÃO ENCONTRADO em R$. Referência fora do Brasil: EUR 84,90 (Botnroll). ESTIMATIVA R$ 400-500 | https://botnroll.com/pt/gsm/5313-m-dulo-comunica-es-cat4-sim7600g-h-4g-150mbps-50mbps-e-posicionamento-gnss-dfrobot-tel0162.html |

### 3. Total

**Protótipo (1 unidade, Wi-Fi, sem LTE, sem frete): R$ 1.135 a R$ 1.690 (ESTIMATIVA; o kit mínimo de fabricação, só laser + moldura do display, usa uma fração do filamento e da chapa).** Soma: painel 60-90; ESP32 68; e-paper 450-750; controlador CN3791 25-45; bateria 15-30; fiação e eletroduto 20-30; PIR 12; LED 10; espelho 100-120; chapa laser 30; filamento 320-480; parafusos 25. O e-paper responde por 40-44% do total e a impressão 3D por ~28%. Com LTE: +R$ 400-500 (ESTIMATIVA).

**Produção (lote de 100, sem LTE): R$ 450 a R$ 700 por unidade (ESTIMATIVA de baixa confiança, sem cotação).** Premissas: e-paper em atacado (R$ 250-400), policarbonato e parafuso antifurto (+R$ 100), restante como no protótipo com desconto de escala. Com LTE e painel de 5 W: +R$ 250-400.

### 4. Comparação com abrigo novo (qualitativa)

- **Abrigo de ônibus novo:** exige obra civil, licença de calçada, estrutura de cobertura, ligação elétrica para iluminação e fica sujeito a licitação. O preço unitário não foi encontrado (a licitação de 2020 previa 4,8 mil abrigos e 500 totens, sem preço nas partes lidas: https://diariodotransporte.com.br/2020/07/28/sptrans-abre-licitacao-para-instalacao-e-reforma-de-pontos-e-abrigos-de-onibus/). Em 2026 a prefeitura anunciou 2 mil abrigos executados pela concessionária sem custo ao município (https://diariodotransporte.com.br/2026/05/22/cidade-de-sao-paulo-tera-dois-mil-abrigos-de-onibus-onde-nao-havia-cobertura/).
- **Painel comercial de previsão:** preço por unidade em SP não encontrado; São José dos Campos licitou 162 painéis em 2026 (valor não lido: https://diariodotransporte.com.br/2026/04/11/sao-jose-dos-campos-sp-licita-162-paineis-com-informacao-em-tempo-real-no-transporte-publico/).
- **O módulo:** não cobre, e não pretende cobrir, o abrigo (sol e chuva). Entrega informação, luz e visão de quem se aproxima, sem obra, em horas de instalação. Os dois se somam. Pedir o valor do edital de São José dos Campos e a planilha da SP Obras (Lei de Acesso à Informação) fecha a comparação numérica.

### 5. OPEX

| Item | Valor | Situação |
| --- | --- | --- |
| Conectividade Wi-Fi | R$ 0 | só se houver ponto de acesso próximo; ponto de ônibus de bairro em geral não tem (ESTIMATIVA) |
| Chip IoT (LTE) | NÃO CONFIRMADO. ESTIMATIVA R$ 10-25/mês | cada requisição tem ~1-2 KB; 1.440 consultas/dia = ~2-3 MB/dia, ~60-90 MB/mês (ESTIMATIVA) |
| Token API Olho Vivo | R$ 0 | cadastro no DevPlace da SPTrans, `pesquisa/olho_vivo.md`; termos de uso e limites não encontrados |
| Manutenção | limpar painel, trocar bateria a cada 2-3 anos | ESTIMATIVA |


## 11. Links e Apêndice C

- Pasta do projeto: https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab
- Kit mínimo: [fabricacao/kit_minimo](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/kit_minimo)
- Impressão 3D: https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/impressao_3d
- Corte a laser: https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/laser
- CAD paramétrico (Python): https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/cad
- MVP do Zonari: https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net
- MakerWorld: LINK PENDENTE
- API Olho Vivo (SPTrans): https://www.sptrans.com.br/desenvolvedores/

### Apêndice C: Especificação de fabricação (gerada pelo CAD)

```
FABRICACAO - Zonari (Maker Lab). Gerado por cad/gerar.py; NAO editar a mao.

Poste: D170 mm (circunferencia 534 mm; PADRAO = estimativa, faixa suportada D150-190) | placa 300x400x2 mm
Ordem vertical no poste (mm do chao): tela e-ink centro 1500 (altura dos olhos) < placa SPTrans 2300-2700 < unidade superior 2740-2949 (fora do alcance).
Duas unidades, cada uma com a MESMA abracadeira + calco. Eletroduto metalico D20 liga as duas (so representado nos renders).

==============================================================================
KIT MINIMO (FABRICAR AGORA) - rubrica: 1 peca a laser + 1 peca impressa. Montadas = prototipo da UNIDADE DE LEITURA.
==============================================================================

IMPRESSAO 3D - FDM Bambu Lab (cubo max 250 mm), 0,2 mm; estanque (watertight), ja na orientacao de impressao.
  moldura_display.stl: 152.6 x 212.6 x 6.3 mm | 39 cm3 | ~1 h 38 min, ~42 g (ESTIMATIVA +-40%)
      material: PETG preto fosco | 3 paredes, 25% | sem suporte (piso frontal na mesa, aro para cima)
  PECA DE TESTE (fabricar ANTES, ~minutos): canto da moldura com o rebaixo e o furo M3 reais
  teste_encaixe.stl: 26.8 x 42.8 x 6.3 mm | 3 cm3 | ~0 h 08 min, ~4 g (ESTIMATIVA +-40%)
      material: PETG preto fosco (o mesmo da moldura) | 3 paredes, 25% | sem suporte (piso frontal na mesa)
  Dica: se faltar tempo, fatiar a 0,28 mm (~-30% de tempo) e 2 paredes.

LASER - MDF ou acrilico 3.0 mm, area util 400x300 mm; gravar primeiro, cortar depois.
  painel_frontal_tela.dxf/.svg: 200.0 x 140.0 mm | corte 675 mm, gravacao 1625 mm2 | ~9 min 
  PECA DE TESTE (cortar ANTES): canto do painel + 3 linhas de gravacao + quadrado de 20 mm para medir o kerf
  teste_encaixe.dxf/.svg: 61.0 x 20.0 mm | corte 187 mm, gravacao 34 mm2 | ~5 min 

  TEMPO TOTAL DO KIT MINIMO: impressao ~1 h 38 min + laser ~9 min (ESTIMATIVAS).

ENCAIXE (so as 2 pecas, sem caixa): o painel de 3 mm assenta no rebaixo da moldura (200.6 x 140.6 mm = painel + folga 0.3 mm por lado; profundidade 4.3 mm). A tela gravada aparece pela janela 163.2 x 97.92 mm.
  Os 4 furos M3 (passagem 3.5 no painel e na moldura) estao alinhados (mesmos pinos: +-92 x +-62 mm). Prototipo isolado: 4x M3x10 ESCAREADO (escareado 90 graus no piso, cabeca rente) + arruela + porca M3; na caixa: 4x M3x16. Detalhes: kit_minimo/LEIA-ME.txt.
  Fotografar: montado de frente (tela gravada na janela) e separado (moldura por tras + painel).

==============================================================================
CAD COMPLETO (OPCIONAL) - restante das unidades; STL/DXF gerados, nada precisa ser fabricado.
==============================================================================

IMPRESSAO 3D (impressao_3d/*.stl). abracadeira_frente/tras e calco_poste valem para AS DUAS unidades (abracadeiras 2x cada; calco_poste.stl e UMA meia-casca: 4x no total).
Folga de encaixe: 0.3 mm.
 UNIDADE DE LEITURA:
  caixa_display.stl: 140.0 x 200.0 x 40.0 mm | 226 cm3 | ~9 h 30 min, ~244 g (ESTIMATIVA +-40%)
      material: PETG (ou ASA, externa) | 4 paredes, 25% (reforcada) | sem suporte (frente para cima); passagem do cabo flat em ponte curta
 UNIDADE SUPERIOR:
  caixa_eletronica.stl: 90.0 x 120.0 x 45.0 mm | 96 cm3 | ~4 h 02 min, ~103 g (ESTIMATIVA +-40%)
      material: PETG (ou ASA, externa) | 3 paredes, 20% | sem suporte (frente para cima)
  suporte_solar_inclinado.stl: 134.4 x 186.0 x 69.0 mm | 105 cm3 | ~4 h 51 min, ~114 g (ESTIMATIVA +-40%)
      material: PETG (ou ASA, externa) | 3 paredes, 20% | SUPORTE sob o teto inclinado de 23 graus (arvore, so toca a peca)
  alojamento_led_pir.stl: 40.0 x 90.0 x 28.0 mm | 21 cm3 | ~0 h 58 min, ~23 g (ESTIMATIVA +-40%)
      material: PETG (ou ASA, externa) | 3 paredes, 20% | SUPORTE sob a aba de fixacao (ou imprimir de ponta-cabeca)
  moldura_espelho.stl: 109.1 x 188.8 x 240.4 mm | 71 cm3 | ~3 h 15 min, ~76 g (ESTIMATIVA +-40%)
      material: PETG (ou ASA, externa) | 4 paredes, 30% | SUPORTE sob o aro e o braco (aro inclinado 18 graus + giro 25 graus)
 COMUNS (abracadeira + calco, por unidade):
  abracadeira_frente.stl: 109.0 x 243.0 x 100.0 mm | 341 cm3 | ~14 h 19 min, ~368 g (ESTIMATIVA +-40%)
      material: PETG (ou ASA, externa) | 4 paredes, 30% | sem suporte (orelhas apoiadas na mesa)
  abracadeira_tras.stl: 103.0 x 243.0 x 100.0 mm | 284 cm3 | ~11 h 55 min, ~306 g (ESTIMATIVA +-40%)
      material: PETG (ou ASA, externa) | 4 paredes, 30% | sem suporte; bolsos sextavados de porca em ponte curta
  calco_poste.stl: 94.8 x 190.6 x 96.0 mm | 304 cm3 | ~12 h 47 min, ~313 g (ESTIMATIVA +-40%)
      material: TPU 95A (ou borracha EPDM cortada a gabarito) | 3 paredes, 15% gyroid | sem suporte; 1 STL = 1 meia-casca
  Total CAD completo (kit + restante, com quantidades): ~128 h de impressao.

Abracadeira: furo da luva dimensionado para D190; o calco de TPU compensa o poste menor (espessura 11.3 mm para D170; ~20 mm em D150; 0 em D190).
Medido o poste real: ajustar POSTE_CIRC em parametros.py e rodar gerar.py (o calco se recalcula).

LASER (CAD completo):
  tampa_eletronica.dxf/.svg: 120.0 x 90.0 mm | corte 415 mm, gravacao 0 mm2 | ~6 min 
  placa_parada_redesenhada.dxf/.svg: 400.0 x 300.0 mm | corte 1379 mm, gravacao 14112 mm2 | ~31 min girada 90 graus para caber
  espelho_disco.dxf/.svg: 180.0 x 180.0 mm | corte 565 mm, gravacao 366 mm2 | ~7 min 
Convencao: VERMELHO = CORTE (DXF layer CORTE cor 1; SVG stroke #ff0000)
           PRETO    = GRAVACAO (DXF layer GRAVACAO cor 7; SVG fill #000000). No DXF a gravacao sao contornos: preencher (fill) no software.
Unidades mm. Texto convertido em curvas (sem fonte).

Parafusos e insertos (CAD completo; contar 2 abracadeiras):
  M5x30 inox + porca M5 + arruela, 8x (2 abracadeiras x 4; producao: parafuso ANTIFURTO snake-eye/pino)
  UNIDADE DE LEITURA: M3x16, 4x (moldura + painel + pinos da caixa; producao: M3 antifurto com pino) | M3x12, 4x (caixa -> bloco da abracadeira)
  UNIDADE SUPERIOR: M3x12, 4x (caixa eletronica -> bloco) | M3x16, 4x (tampa -> pinos) | M3x12, 2x (cunha solar) | M3x12 + porca M3, 2x (alojamento LED/PIR) | M3x12 + porca M3, 2x (braco do espelho)
  Insertos de latao M3 (rosca a quente, 4,0 x 5 mm) OPCIONAIS: nos pinos das caixas e nos furos dos blocos.
  Comprar: espelho convexo acrilico D180 mm (flecha ~10 mm) | painel solar ~3 W / 6 V (ESTIMATIVA 170x130x3 mm: confirmar) | e-ink 7,5 pol Waveshare + driver | eletroduto metalico D20 mm.

Unidade de leitura (producao): caixa reforcada (parede 3.2 mm), e-ink no rebaixo da placa-suporte, janela de policarbonato 6 mm no lugar do painel de laser, parafusos antifurto; sem bateria nem eletronica exposta. Cabo entra pelo prensa-cabo lateral +Y (D12).
Unidade superior: caixa eletronica 120x90x45 mm (ESP32, controlador solar, 18650) fechada pela tampa a laser; cunha solar 23 graus (latitude de SP), face para o norte, painel ~3 W / 6 V colado no bolsao.
Espelho: D180 mm, aro inclinado 18 graus PARA BAIXO e girado 25 graus para fora do poste: quem espera sob a unidade (olhos ~1,6 m) enxerga a calcada atras/esquina.
Producao: policarbonato anti-impacto, parafuso antifurto.
```
