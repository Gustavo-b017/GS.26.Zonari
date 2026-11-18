# Módulo solar para ponto de ônibus de bairro

## 1. Resumo e mapa da rubrica

**Cidadão afetado e problema.** Quem espera ônibus em ponto de bairro de São Paulo que só tem o totem da SPTrans com uma folha de rotas de papel: sem previsão de chegada, sem luz e sem ver quem se aproxima por trás. Idosos, pessoas com baixa visão, cadeirantes e mulheres que esperam à noite são os mais afetados (seção 2).

**Solução.** Duas unidades presas ao totem existente **sem furar** (o totem é patrimônio da SPTrans), por sanduíches de chapas a laser prensados com barras roscadas M6, ligadas por cabo em eletroduto metálico. A **unidade de leitura** tem na frente uma **placa de rota** durável (MDF gravado a laser, no lugar da folha de papel que descasca) e, atrás, o e-ink de 7,5" com a previsão do próximo ônibus (API Olho Vivo, SPTrans), centro da tela a ~1,50 m. A **unidade superior** é um "chapéu" no topo do totem (acima de 2,37 m, fora do alcance de vandalismo) com painel solar a 23°, caixa de eletrônica e bateria, LED com sensor de presença e espelho convexo de Ø180 mm. A solução é passiva: sem app, sem QR code.

**Evidência.** CAD do original e do redesign (seções 3 e 4), maquete 1:10 do redesign em 3D, em peça única (arquivo `maquete_completa.stl`) (seções 5 e 6), antes e depois com ODS (seção 7) e publicação no MakerWorld (seção 8). O módulo é a parte física do Zonari, app de mapa de risco por hexágono H3 para quem anda a pé em SP.

**Mapa da rubrica para as seções deste PDF**

| Etapa | Critério da rubrica (pontos) | O que o enunciado pede | Seção | Pág. |
| --- | --- | --- | --- | --- |
| 01 e 02 Escolher, observar e medir | Diagnóstico do original (2,0) | Fotos no local, medidas em croqui, quem é afetado | 2. Diagnóstico do original | 4 |
| 03 Modelar o original | Modelo do original (2,0) | CAD simplificado ao que importa | 3. Modelo do original em CAD | 10 |
| 04 Redesenhar | Modelo do redesign (3,0) | Versão melhorada em CAD, lado a lado com o original | 4. Modelo do redesign em CAD, lado a lado | 11 |
| 05 Fabricar | Peças fabricadas (3,0) | Ao menos 1 peça por laser ou 3D (um processo basta), arquivos e fotos | 5. Peças fabricadas: arquivos; 6. Peças fabricadas: fotos | 15 e 19 |
| 06 Comparar e publicar | Antes e depois e ODS (2,0) | O que falhava, o que mudou, ganho, ODS | 7. Antes e depois e ODS | 21 |
| 06 Comparar e publicar | Publicação no MakerWorld (1,5) | Título, descrição, fotos, arquivos, crédito da peça baixada, link no PDF | 8. Publicação no MakerWorld | 23 |
| Entrega | Organização do PDF (0,5) | Seções do enunciado e links clicáveis | Este mapa, sumário e seção 11 | 27 |
| Bônus | Peça baixada integrada (+0,5) | Função real no projeto, creditada com link | 8. Publicação no MakerWorld (crédito) | 23 |

Apoio ao redesign: Apêndice A (energia, seção 9), Apêndice B (CAPEX e OPEX, seção 10) e Apêndice C (especificação de fabricação).

**Links**

- Pasta com CAD, arquivos de fabricação, fotos e textos: https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab
- Maquete 1:10 (peça fabricada `maquete_completa.stl`): [fabricacao/maquete](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/maquete)
- Protótipo virtual online (público, sem login): https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net/v/maquete-6ebb00a0/
- MakerWorld: https://makerworld.com/pt/models/3636256-solar-totem-module-for-bus-stops-zonari
- App Zonari (MVP hospedado, plataforma de que o totem faz parte): https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net
- Repositório: https://github.com/Gustavo-b017/GS.26.Zonari

## 2. Etapas 01 e 02: Diagnóstico do original

Fotos no local, medidas em croqui e quem é afetado (rubrica Diagnóstico).

![Foto de campo 1: o totem de ônibus de longe, R. Cardoso de Almeida (2026-11-12)](../campo/ponto_longe.jpg)

![Foto de campo 2: a folha de rotas de papel de perto](../campo/folha_rotas.jpg)

![Foto de campo 3: a base do totem chumbada no piso](../campo/fixacao_totem.jpg)

![Foto de campo 4: lata de energético de 473 ml (Ø66) encostada no totem (primeira estimativa; a medida final vem da trena)](../campo/escala_lata.jpg)

![Foto de campo 5: adesivo arrancado e cola raspada na face do totem](../campo/adesivo_arrancado.jpg)

![Foto de campo 6: trena na face larga (frontal) do totem, 250 mm (2026-11-16)](../campo/trena_face_frontal.png)

![Foto de campo 7: trena na face estreita do totem, 66 mm](../campo/trena_face_estreita.png)

![Foto de campo 8: trena na altura do totem, 2.400 mm](../campo/trena_altura.png)

![Croqui cotado do original (gerado do CAD; medidas do totem em mm, medidas com trena em 2026-11-16)](../renders/cotas_original.png)


### 1. Objeto escolhido

O objeto é o **totem de identificação do ponto de ônibus da SPTrans**, visto em campo em 2026-11-12 na R. Cardoso de Almeida (folha "R. Cardoso de Almeida, nº 414", de 14/05/2026; fotos de 2 totens). É um **perfil metálico retangular oco, marrom, independente, chumbado no piso** (sem flange visível, topo reto e aberto). Não é poste nem placa presa em poste. Na face frontal têm a folha de rotas de papel (centro ~1,6 m), o ícone de cadeirante (~1,97 m) e o ícone de ônibus (~2,20 m). Ali passam as linhas 175P/10 Ana Rosa, 875A/10 Perdizes, 875P/10 Metrô Ana Rosa e 975A/10 Metrô Ana Rosa. Não há abrigo, luz própria nem previsão de chegada. O GeoSampa descreve a parada como espaço demarcado por totem ou cobertura (fonte: base GeoSampa "Pontos de ônibus", https://metadados.geosampa.prefeitura.sp.gov.br/geonetwork/srv/api/records/6f855861-ad76-4905-b3e4-93203ed05b2c).

**Problemas vistos no campo.** A folha de rotas é de papel colado: vulnerável a chuva e a arranque. Sob o ícone do totem há adesivo arrancado e cola raspada (`campo/adesivo_arrancado.jpg`). Um dos 2 totens fica sob copa de árvore, o que dá sombra parcial a um painel solar.

### 2. Qual é a falha

1. **Sem informação de chegada.** A informação existe online (app/site Olho Vivo, http://olhovivo.sptrans.com.br/), mas não no ponto. Quem não tem celular, plano de dados ou bateria não tem como saber.
2. **Sem luz própria e sem visibilidade.** A pessoa espera no escuro, sem ver quem se aproxima por trás ou pela esquina.
3. **Sem abrigo.** Sol e chuva. O programa municipal de 2 mil novos abrigos (maio/2026) é a resposta oficial, mas não cita previsão de chegada (fonte: https://diariodotransporte.com.br/2026/05/22/cidade-de-sao-paulo-tera-dois-mil-abrigos-de-onibus-onde-nao-havia-cobertura/).
4. **Painel de previsão é piloto.** O "Itinerário Digital" tem painéis com previsão em tempo real em 12 pontos (2025; dados Cittamobi/SPTrans, GPS a cada 30 s). Não foi encontrada expansão planejada (fontes: https://prefeitura.sp.gov.br/web/obras/w/itiner%C3%A1rio-digital-leva-inova%C3%A7%C3%A3o-e-acessibilidade-%C3%A0s-paradas-de-%C3%B4nibus-de-s%C3%A3o-paulo e https://diariodotransporte.com.br/2025/11/20/sptrans-mostra-na-arena-antp-como-a-virada-digital-deve-reorganizar-o-transporte-por-onibus-em-sao-paulo/).
5. **Não há dado público de quantos pontos têm só o totem, nem de iluminação por ponto.** Não foi encontrado número oficial atualizado (a licitação de 2020 previa 4,8 mil abrigos e 500 totens para mais de 4 mil endereços de parada; https://diariodotransporte.com.br/2020/07/28/sptrans-abre-licitacao-para-instalacao-e-reforma-de-pontos-e-abrigos-de-onibus/).

### 3. Quem é afetado

| Perfil | O que sofre | Dado (fonte) |
| --- | --- | --- |
| Quem espera ônibus em SP | Espera longa e sem previsão | Espera média de 24 min em 2024, 3 min a mais que em 2023; 27 min na zona leste (Rede Nossa São Paulo, Viver em SP 2024; relatório: https://nossasaopaulo.org.br/wp-content/uploads/2019/01/Viver-em-SP-2024_Mobilidade_resumida.pdf; número lido em notícia, confirmar no PDF) |
| Mulheres | Assédio e violência no deslocamento | 97% já sofreram assédio em transporte (2019, 1.081 mulheres; amostra não probabilística, patrocinada por empresa de aplicativo; https://agenciabrasil.ebc.com.br/direitos-humanos/noticia/2019-06/pesquisa-mostra-que-97-das-mulheres-sofreram-assedio-em-transporte). Pesquisa de 2024 (mais de 4 mil mulheres): 71% relatam violência ao se deslocar; entre as vítimas, 45% dizem que foi no ônibus (resumo em https://pt.org.br/transporte-ameaca-de-assalto-estupro-sequestro-e-importunacao-assustam-brasileiras/; confirmar no relatório original) |
| Trabalhadores de turno | Esperam à noite/madrugada sem previsão | ESTIMATIVA: principal público do painel |
| Idosos e pessoas com deficiência | Sem abrigo; folha de rotas de papel pequena e vulnerável | Abrigos novos são a resposta oficial (fonte acima) |
| Quem não tem smartphone ou dados | Dependem da informação física | Percentual em SP: não encontrado |
| Moradores de periferia | Espera maior, menos cobertura | 27 min na zona leste (fonte acima); cobertura de abrigo/painel por bairro: não encontrada |

Limite dos dados: não há índice de crime por ponto de ônibus publicado pela SSP. Esse cruzamento é o que o Zonari faz (BOs + relatos por hexágono H3).

### 4. Contexto visual (Street View)

O diagnóstico usa uma visita de dia (2026-11-12), sem visita noturna nem entrevistas. A situação noturna é inferida dos dados públicos acima e do Street View de paradas de bairro (busca: https://www.google.com/maps/search/ponto+de+onibus+sao+paulo; referências adicionais em `pesquisa/referencias_visuais.md`). Cada print de Street View usado deve citar o endereço e a data da imagem. As fotos de campo de dia estão na seção 5.

### 5. Fotos de campo (dia) e medidas (croqui)

Fotos de 2026-11-12 (nomes em `campo/LEIA-ME.md`): ponto de longe, folha de rotas de perto, base chumbada no piso, lata de energético de 473 ml e adesivo arrancado. Em 2026-11-16 o dono mediu o totem com trena (5 fotos `campo/trena_*.png`). O croqui cotado está em `renders/cotas_original.png`.

| Medida | Valor usado no CAD | Fonte e confiança |
| --- | --- | --- |
| Profundidade do totem (`TOTEM_P`, face estreita) | 66 mm | MEDIDO COM TRENA em 2026-11-16 (a estimativa por foto com a lata dava 90 mm: errada em 24 mm) |
| Largura da face frontal (`TOTEM_L`, face larga) | 250 mm | MEDIDO COM TRENA em 2026-11-16 (a estimativa por foto dava 240 mm) |
| Altura do totem (`TOTEM_A`) | 2.400 mm | MEDIDO COM TRENA em 2026-11-16 (confirma a estimativa por foto) |
| Espessura da parede (`TOTEM_PAREDE`) | 2 mm | PADRAO (desconhecida) |
| Folha de rotas | 1,35 a 1,85 m do piso | ESTIMATIVA por foto |
| Ícone de cadeirante | centro ~1,97 m | ESTIMATIVA por foto |
| Ícone de ônibus | centro ~2,20 m | ESTIMATIVA por foto |
| Altura do centro da tela (unidade de leitura) | ~1.500 mm | valor de projeto (ESTIMATIVA; faixa da NBR 9050 não confirmada) |
| Topo da unidade superior (espelho no ponto mais baixo) | espelho a ~2.372 mm, acima do topo do totem | valor do CAD (`cad/parametros.py`), não é norma |

As medidas da SPTrans não são públicas (o manual DV.02.001 é confidencial; ver `pesquisa/dimensoes.md`). O CAD suporta largura de 220 a 260 mm e profundidade de 60 a 80 mm (faixa em torno do medido, para outros totens da rede); fora disso a verificação do CAD falha. As medidas do totem (`TOTEM_L/P/A`) vêm de trena; as demais linhas da tabela seguem estimadas por foto.


## 3. Etapa 03: Modelo do original em CAD

O original foi simplificado ao que importa: o **totem retangular oco** (250 x 66 mm, altura 2.400 mm, chumbado no piso), a folha de rotas de papel (z 1,35 a 1,85 m) e os ícones de cadeirante (centro ~1,97 m) e de ônibus (centro ~2,20 m). As três medidas do totem foram **tiradas com trena em 2026-11-16** (fotos 6 a 8): face larga (frontal, onde ficam a folha, os ícones e o adesivo arrancado) 250 mm, face estreita 66 mm e altura 2.400 mm. A estimativa anterior por foto, com a lata de 473 ml como escala, dava 240 x 90 mm: a trena corrigiu a profundidade em 24 mm. Posição da folha e dos ícones segue ESTIMATIVA por foto. O modelo é paramétrico (`cad/parametros.py`, `TOTEM_L/P/A`): trocando o valor, o CAD, os renders e os arquivos de fabricação se regeneram (seção 2).

![Modelo do original em CAD](../renders/original.png)

## 4. Etapa 04: Modelo do redesign em CAD, lado a lado com o original

A imagem abaixo põe o original (esquerda) e o redesign (direita) na mesma escala.

![Original (esquerda) e redesign (direita) lado a lado](../renders/lado_a_lado.png)

![Modelo do redesign em CAD](../renders/redesign.png)

![Croqui cotado do redesign (alturas em mm)](../renders/cotas_redesign.png)

![Vista explodida do redesign](../renders/explodida.png)

![Redesign visto por trás: caixa do e-ink na chapa traseira e eletroduto](../renders/redesign_traseira.png)


[DECIDIDO 2026-11-12, após visita de campo] O totem metálico da SPTrans é patrimônio público e não pode ser furado. O redesign usa **duas unidades presas ao próprio totem por pressão**, ligadas por cabo em eletroduto metálico:

- **Unidade de leitura** (centro da tela a ~1,50 m): "sanduíche" de duas chapas a laser de 300 x 400 mm, um pouco mais largas que o totem, prensadas por 4 barras roscadas M6 que passam pelos lados do totem. A chapa da **frente é a placa de rota** (MDF gravado a laser, z 1.350 a 1.750 mm), que substitui a folha de papel que descasca. A chapa de **trás** carrega a caixa do e-ink de 7,5", na face traseira. Os ícones oficiais da frente (cadeirante e ônibus) ficam livres.
- **Unidade superior** ("chapéu" em U invertido no topo): chapa horizontal apoiada no topo do totem (2.400 mm) e 2 chapas verticais curtas (2.310 a 2.400 mm, acima do ícone de ônibus), presas por barra roscada M6. Em cima: caixa de eletrônica e bateria, LED com PIR e espelho convexo, com o painel solar a 23° como "chapéu" contra a chuva. Pilha de 2.372 a 2.562 mm (espelho no ponto mais baixo).

### 1. Componentes

| Unidade | Componente | Função | Spec |
| --- | --- | --- | --- |
| Superior | Painel solar | Energia sem tomada | ~3 W / 6 V, inclinado 23° (latitude de SP), voltado ao norte |
| Superior | Caixa de eletrônica e bateria | Abriga ESP32, controlador solar e bateria | ESP32, controlador CN3791 MPPT 6 V (o TP4056 não aceita painel de 6 V; ver `energia.md`), 1-2 células 18650 |
| Superior | LED + sensor PIR | Luz só quando há gente | LED ~1 W; PIR HC-SR501; alojamento pendurado sob a aba do chapéu |
| Superior | Espelho convexo | Ver quem vem por trás/esquina | Ø180 mm, inclinado 18° para baixo, 25° de giro |
| Superior | Chapéu (chapa horizontal + 2 verticais) | Apoia a unidade no topo do totem | MDF 3 mm no protótipo; na produção, UMA chapa de alumínio dobrada em U |
| Leitura | Display e-ink | Previsão do próximo ônibus | 7,5" 800x480 (área visível 163 x 98 mm); dados da API Olho Vivo (SPTrans) |
| Leitura | Caixa reforçada | Protege o e-ink | Janela de policarbonato 6 mm (produção), parafusos antifurto |
| Leitura | Placa de rota (frente) | Identifica o ponto, durável | MDF 3 mm, 300 x 400 mm, gravado: ícone, nome do ponto e as 4 linhas (175P/10, 875A/10, 875P/10, 975A/10) |
| Leitura | Chapa traseira | Carrega a caixa do display | 300 x 400 mm, face traseira do totem; sem gravação |
| Ambas | Barra roscada M6x110 + porca + arruela larga + EVA 2 mm | Prende o sanduíche sem furar | 4 barras por unidade, a ±140 mm do eixo (fora da seção máxima do totem); EVA antiderrapante entre chapa e totem; porca antifurto na produção |
| Entre as duas | Cabo em eletroduto metálico (Ø20 mm) | Leva dados e energia ao e-ink | Pela face traseira, ao lado da caixa de leitura; só representado nos renders |

O CAD paramétrico (`cad/`) gera as peças de fabricação e os renders do original e do redesign. A cinta/abraçadeira e o calço do desenho de 2026-11-11 foram descartados: a barra roscada com EVA é o que prende.

### 2. Decisões de projeto

- **Por que passivo (sem app, sem QR, sem campanha).** Foi descartada a placa com QR code: é frágil, exige conscientização do usuário e o QR adesivo malicioso (quishing) é um vetor de golpe. A informação fica no totem, sem exigir celular.
- **Por que no totem existente, sem furar.** O totem já está em cada ponto e é da SPTrans: furar não é opção. Prensar duas chapas com barras que passam pelos lados evita obra, furo e licença. Faixa suportada: largura 220 a 260 mm e profundidade 60 a 80 mm (o aperto das porcas absorve a diferença; as chapas não mudam).
- **Por que a placa de rota na frente.** A folha de papel da SPTrans descasca (adesivo arrancado, cola raspada) e é vulnerável a chuva. A placa de MDF gravado ocupa o mesmo lugar (z 1,35 a 1,75 m), repete o nome do ponto e as linhas e deixa os ícones oficiais livres. Na produção, alumínio ou policarbonato.
- **Por que a tela fica atrás.** A frente é de quem espera o ônibus e já tem a placa de rota; a caixa do e-ink na face traseira não cobre folha nem ícone e fica protegida pela chapa.
- **Por que duas unidades.** Painel, bateria, LED e espelho precisam estar altos (acima do topo do totem, 2,4 m) para ficar fora do alcance de vandalismo e ver por cima de quem está na calçada. O display, para leitura confortável, fica com o centro a ~1,50 m (ESTIMATIVA de projeto; a faixa da NBR 9050 não foi confirmada, então o texto não cita norma). A unidade de leitura não guarda bateria nem eletrônica.
- **Por que e-ink.** Consome só na atualização, é legível sob sol direto e não tem backlight que atraia vandalismo ou ofusque. É o tipo de display usado em pilotos solares de pontos de ônibus em outras cidades (Sydney, Filadélfia/SEPTA, Dubai; links em `pesquisa/referencias_visuais.md`; fontes de fornecedor e imprensa setorial).
- **Por que 23°.** Latitude de SP (cerca de 23,5° S). Inclinação igual à latitude maximiza a geração anual de painel fixo voltado ao norte (CRESESB/SunData; slides de curso da USP citam 23° como ótimo para SP). Ajuda também a escorrer chuva e poeira. Observação de campo: um dos totens fica sob copa de árvore; ali o painel tem sombra parcial e a geração cai (efeito não medido; ver `energia.md`).
- **Por que PIR para a luz.** A luz fica apagada quase toda a noite (economia) e acende quando alguém chega.
- **Por que espelho.** O passageiro fica de frente para a rua e de costas para a calçada. O espelho convexo dá campo de visão amplo de quem se aproxima.
- **Como a segurança melhora (lógica).** Quem sabe que o ônibus chega em 12 min espera em local seguro e sai na hora: o tempo exposto cai. A conta está em `antes_depois.md`. Não há medição de campo do efeito: é argumento, não resultado.

### 3. Antivandalismo e materiais: produção x protótipo

| Item | Produção | Protótipo |
| --- | --- | --- |
| Chapéu do topo | Uma chapa de alumínio dobrada em U | MDF 3 mm cortado a laser (chapa horizontal + 2 verticais) |
| Placa de rota e chapa traseira | Alumínio ou policarbonato | MDF 3 mm gravado/cortado a laser |
| Carcaças | Policarbonato compacto anti-impacto 3 mm | PETG impresso em 3D |
| Janela da unidade de leitura | Policarbonato 6 mm | Painel frontal em MDF ou acrílico 3 mm (corte a laser) |
| Display | e-ink real com ESP32 | Simulado, gravado a laser no painel frontal (funcional é upgrade opcional) |
| Espelho | Espelho de segurança convexo Ø180 mm | Disco de acrílico espelhado |
| Fixação | Barra roscada M6 inox, porca antifurto, EVA | Barra roscada M6 comum, porcas e EVA |
| Parafusos | Antifurto (snake-eye/pino) | M3 e M6 comuns |
| Altura | Pilha da unidade superior de 2,37 a 2,56 m; centro da tela a ~1,50 m | Modelo/protótipo em bancada; não instalado em via pública |

### 4. Alternativas descartadas

| Alternativa | Por que foi descartada |
| --- | --- |
| Placa com QR code | Frágil; exige conscientização; QR adesivo malicioso (quishing); depende de celular e dados |
| Cinta/abraçadeira bipartida com calço (desenho de 2026-11-11) | Era para poste cilíndrico; o objeto real é um perfil retangular, e a cinta não segura sem furar |
| Furar o totem | Patrimônio da SPTrans |
| Luminária de pedestre | CAPEX alto, exige obra e rede elétrica |
| Abrigo novo completo | A prefeitura já executa 2 mil abrigos (2026); obra civil, licitação, concessionária; não cabe em protótipo |
| Painel comercial de previsão | Só 12 pontos piloto em SP; preço não encontrado |
| App ou QR para a previsão | Reintroduz o problema do QR e exige celular |

O que é fabricado é uma única peça: a maquete 1:10 do redesign, `maquete_completa.stl`, impressa em 3D (totem encurtado, tudo fundido, seção 5 do relatório). A atividade aceita um só processo de fabricação, e a equipe usa a impressão 3D. O kit de peças, as chapas a laser da maquete e os arquivos em tamanho real (incluindo a chapa traseira de 3 mm e a moldura do display) são arquivos de fabricação para reprodução, não fabricados.


## 5. Etapa 05: Peças fabricadas, arquivos de fabricação

[DECIDIDO 2026-11-16] **A única peça fabricada é a maquete 1:10 do redesign, impressa em 3D numa peça só: `maquete_completa.stl`.** A atividade permite fabricar o protótipo com um único processo (impressão 3D ou corte a laser) e exige ao menos uma peça fabricada (itens 3 e 5.3 do enunciado); a equipe usa a impressão 3D. Medidas e espaçamentos reais x 0,1. O totem é **encurtado**: o trecho de 0,10 a 1,30 m é removido e marcado por um friso de "altura encurtada"; sobra um toco sobre uma base de 60 x 40 x 3 mm, com ~140 mm de altura. Do sanduíche para cima tudo está em escala e com as distâncias reais (centro da tela a 30 mm da base). A peça sai com todo o redesign fundido (chapas, display, eletrônica, LED e espelho), com suporte, ~2 h 47 min e ~39 g.

Os demais arquivos são **arquivos de fabricação para reprodução, não fabricados nesta entrega**: o kit de montagem da maquete (5 STL `*_maq`), as chapas a laser de 1,5 mm, o teste de encaixe e os arquivos em tamanho real (STL e DXF/SVG, 7 e 8 peças; ~24 h e ~602 g; estimativas). **Ajustes fora de escala** (limite de máquina): chapas de 32 mm de largura (real 30 mm), texto da placa de rota com altura >= 1,5 mm e pinos de 15 mm. Pasta da maquete no GitHub: [fabricacao/maquete](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/maquete).

![Maquete 1:10 montada](../renders/maquete_montada.png)

![Maquete 1:10: vista explodida](../renders/maquete_explodida.png)

![Kit de montagem opcional da maquete (peças 3D e chapas; não fabricado)](../renders/maquete_kit.png)

### 5.1 Procedimento de fabricação

1. **Imprimir** `maquete_completa.stl` em 3D (PETG ou PLA, 0,12 mm, bico 0,4, 2 perímetros), **com suporte**. A peça já vem montada: não há colagem nem pinos.
2. **Conferir** ícones livres, placa de rota na zona da folha e conjunto superior acima dos ícones; **fotografar** em `campo/prototipo/maquete_completa.jpg` (nomes em `campo/LEIA-ME.md`). [DECIDIDO 2026-11-17] A impressão pelo aluno foi dispensada pelo professor; a foto é opcional e o protótipo virtual (seção 6.1) a substitui no PDF.

Montagem opcional do kit (só para quem reproduzir; não fabricada): teste de encaixe `teste_encaixe_maq`, chapas a laser, colar display, LED/PIR, eletrônica e espelho, encaixar as chapas verticais no chapéu e passar 8 pinos de arame Ø1 mm.

Parâmetros de impressão (e do kit opcional): `fabricacao/maquete/LEIA-ME.txt`. Folha de 1 página da maquete: [fabricacao/folha_fabricacao.pdf](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/folha_fabricacao.pdf).

### 5.2 Arquivos (DXF/SVG e STL)

| Pasta (link) | Arquivos |
| --- | --- |
| [maquete/](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/maquete) (maquete 1:10: `maquete_completa.stl` é a peça fabricada; o resto é opcional) | chapa_traseira_maq.dxf (18 KB); chapa_traseira_maq.svg (1 KB); chapa_vertical_topo_maq.dxf (17 KB); chapa_vertical_topo_maq.svg (1 KB); chapeu_topo_maq.dxf (18 KB); chapeu_topo_maq.svg (1 KB); display_maq.stl (2 KB); eletronica_maq.stl (11 KB); espelho_maq.stl (15 KB); led_pir_maq.stl (19 KB); LEIA-ME.txt (4 KB); maquete.png (31 KB); maquete_completa.stl (146 KB); placa_rota_maq.dxf (96 KB); placa_rota_maq.svg (33 KB); Prints.3D (4 KB); teste_encaixe_maq.dxf (17 KB); teste_encaixe_maq.svg (1 KB); totem_maq.stl (13 KB) |
| [folha_fabricacao.pdf](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/folha_fabricacao.pdf) | 1 página da maquete |
| [impressao_3d/](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/impressao_3d) (produção em tamanho real, STL, não fabricada) | alojamento_led_pir.stl (19 KB); caixa_display.stl (75 KB); caixa_eletronica.stl (73 KB); moldura_display.stl (60 KB); moldura_espelho.stl (37 KB); suporte_solar_inclinado.stl (23 KB); teste_encaixe.stl (16 KB) |
| [laser/](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/laser) (produção em tamanho real, DXF e SVG, não fabricada) | chapa_traseira.dxf (18 KB); chapa_traseira.svg (1 KB); chapa_vertical_topo.dxf (17 KB); chapa_vertical_topo.svg (1 KB); chapeu_topo.dxf (19 KB); chapeu_topo.svg (1 KB); espelho_disco.dxf (17 KB); espelho_disco.svg (1 KB); painel_frontal_tela.dxf (47 KB); painel_frontal_tela.svg (15 KB); placa_rota.dxf (95 KB); placa_rota.svg (43 KB); tampa_eletronica.dxf (17 KB); tampa_eletronica.svg (1 KB); teste_encaixe.dxf (18 KB); teste_encaixe.svg (1 KB) |

### 5.3 Tempos e massas (estimativas do CAD)

Fonte: `fabricacao/maquete/LEIA-ME.txt` (maquete: só `maquete_completa` é fabricada) e `fabricacao/LEIA-ME.txt` (produção em tamanho real, marcada), texto integral no Apêndice C. Tempo e massa são estimativa por volume, com erro de cerca de 40%.

| Peça | Processo | Dimensões (mm) | Tempo e massa (estimativa) |
| --- | --- | --- | --- |
| maquete_completa (FABRICADA) | impressão 3D | 60.0 x 50.8 x 140.5 | ~2 h 47 min, ~39 g |
| totem_maq (opcional, não fabricada) | impressão 3D | 60.0 x 40.0 x 123.0 | ~1 h 54 min, ~29 g |
| display_maq (opcional, não fabricada) | impressão 3D | 16.0 x 22.0 x 6.0 | ~0 h 07 min, ~2 g |
| eletronica_maq (opcional, não fabricada) | impressão 3D | 13.4 x 18.6 x 15.8 | ~0 h 07 min, ~2 g |
| led_pir_maq (opcional, não fabricada) | impressão 3D | 4.0 x 7.0 x 3.6 | ~0 h 00 min, ~0 g |
| espelho_maq (opcional, não fabricada) | impressão 3D | 11.0 x 19.1 x 24.9 | ~0 h 02 min, ~1 g |
| placa_rota_maq (opcional, não fabricada) | laser | 32.0 x 40.0 | ~5 min |
| chapa_traseira_maq (opcional, não fabricada) | laser | 32.0 x 40.0 | ~5 min |
| chapeu_topo_maq (opcional, não fabricada) | laser | 27.0 x 17.9 | ~5 min |
| chapa_vertical_topo_maq (opcional, não fabricada) | laser | 32.0 x 10.5 | ~5 min |
| teste_encaixe_maq (opcional, não fabricada) | laser | 23.0 x 7.5 | ~5 min |
| moldura_display (produção, tamanho real) | impressão 3D | 152.6 x 212.6 x 6.3 | ~1 h 38 min, ~42 g |
| teste_encaixe (produção, tamanho real) | impressão 3D | 26.8 x 42.8 x 6.3 | ~0 h 08 min, ~4 g |
| painel_frontal_tela (produção, tamanho real) | laser | 200.0 x 140.0 | ~9 min |
| placa_rota (produção, tamanho real) | laser | 400.0 x 300.0 | ~19 min |
| teste_encaixe (produção, tamanho real) | laser | 61.0 x 20.0 | ~5 min |
| caixa_display (produção, tamanho real) | impressão 3D | 140.0 x 200.0 x 40.0 | ~9 h 29 min, ~244 g |
| caixa_eletronica (produção, tamanho real) | impressão 3D | 90.0 x 120.0 x 45.0 | ~4 h 02 min, ~104 g |
| suporte_solar_inclinado (produção, tamanho real) | impressão 3D | 134.4 x 186.0 x 69.0 | ~4 h 51 min, ~114 g |
| alojamento_led_pir (produção, tamanho real) | impressão 3D | 40.0 x 90.0 x 28.0 | ~0 h 58 min, ~23 g |
| moldura_espelho (produção, tamanho real) | impressão 3D | 109.1 x 188.8 x 240.5 | ~3 h 15 min, ~76 g |
| chapa_traseira (produção, tamanho real) | laser | 400.0 x 300.0 | ~7 min |
| tampa_eletronica (produção, tamanho real) | laser | 120.0 x 90.0 | ~6 min |
| chapeu_topo (produção, tamanho real) | laser | 270.0 x 162.0 | ~6 min |
| chapa_vertical_topo (produção, tamanho real) | laser | 300.0 x 93.0 | ~6 min |
| espelho_disco (produção, tamanho real) | laser | 180.0 x 180.0 | ~7 min |

### 5.4 Pranchas dos arquivos da maquete (peça fabricada e opcionais)

![Prancha de peças (laser)](_prancha_laser.png)

![Prancha de peças (3d)](_prancha_3d.png)

## 6. Etapa 05: Peças fabricadas, fotos do protótipo

![Maquete 1:10 (peça maquete_completa): foto da peça impressa ou, sem foto, o protótipo virtual (frente com a placa de rota, trás com o display e vista diagonal)](../campo/prototipo/maquete_completa.jpg|../prototipo_virtual/prints/01_frente_placa.png|../prototipo_virtual/prints/02_tras_tela.png|../prototipo_virtual/prints/04_diagonal.png)

### 6.1 Protótipo virtual colorido

[DECIDIDO 2026-11-17] **A impressão pelo aluno foi dispensada pelo professor (2026-11-17): a entrega é o arquivo `maquete_completa.stl`; o Maker Lab imprime conforme a disponibilidade.** Por isso o aluno não imprime nem fotografa a peça. Para mostrar o projeto funcionando sem impressão, o CAD gera a mesma maquete 1:10 com as peças separadas e coloridas, e uma página 3D interativa a exibe: **prototipo_virtual/prototipo_virtual.html** (abre por duplo clique, offline, sem servidor; funciona no celular e no computador). **Cópia hospedada, pública e sem login:** https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net/v/maquete-6ebb00a0/

A página gira e dá zoom no modelo, tem atalhos de câmera (frente, trás, topo, diagonal) e uma legenda: cada peça tem sua cor e função, e o toque a isola. Cinza e marrom são a infraestrutura que já existe (totem, base, ícones); as demais cores são as peças novas do redesign. Na frente, a placa de rota traz o texto gravado do CAD; atrás, o display e-ink simula as 4 linhas reais da folha da SPTrans (intervalos da folha, contagem regressiva, "CHEGANDO" no zero, flash de refresh e velocidade 1x/10x/60x). O LED acende por ~30 s ao simular a chegada de alguém (PIR). É simulação: não há firmware. Prints em celular (390 x 844): topo com o chapéu, legenda das peças e uma peça isolada.

![Protótipo virtual: topo (chapéu), legenda das peças e o painel solar isolado](../prototipo_virtual/prints/03_topo_chapeu.png+../prototipo_virtual/prints/05_legenda.png+../prototipo_virtual/prints/06_peca_isolada.png)

## 7. Etapa 06: Antes e depois e ODS


### 1. Tabela antes x depois

| Critério | Antes (totem com folha de papel) | Depois (módulo no totem) |
| --- | --- | --- |
| Informação | Nenhuma de chegada; só a folha de rotas de papel | Próximos ônibus e minutos de espera no e-ink (API Olho Vivo); sem dado, mostra "sem dados" com a hora da última atualização |
| Identificação e rotas | Folha de papel colada (R. Cardoso de Almeida, nº 414): descasca, cola raspada e adesivo arrancado vistos em campo (2026-11-12), vulnerável a chuva | **Placa de rota durável** em MDF gravado a laser (alumínio ou policarbonato na produção), mesmo lugar (1,35 a 1,75 m), com nome do ponto e as 4 linhas; ícones oficiais intactos |
| Iluminação | Sem luz própria; depende de poste de rua | LED com sensor de presença, alimentado por painel solar |
| Visibilidade de trás/esquina | Passageiro de costas para a calçada, sem ver quem chega | Espelho convexo Ø180 mm voltado para fora (unidade superior) |
| Altura de leitura | Não se aplica (sem tela) | Tela com centro a ~1,50 m em unidade própria, legível para baixa visão, idosos e cadeirantes (altura ESTIMATIVA de projeto) |
| Tempo exposto (estimativa) | Espera inteira no ponto (média SP 24 min, zona leste 27 min) | Menos tempo no ponto: a pessoa chega perto da hora do ônibus (conta abaixo) |
| Energia | Não usa | Autônomo: painel solar de ~3 W, controlador CN3791 e bateria na unidade superior (`energia.md`) |
| Obra necessária | Nenhuma | Nenhuma obra civil e nenhum furo no totem: 2 sanduíches de chapas prensados por barras roscadas M6, ligados por cabo em eletroduto; instalação em horas (ESTIMATIVA, não testada em campo) |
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

Link da publicação: https://makerworld.com/pt/models/3636256-solar-totem-module-for-bus-stops-zonari

| Item da rubrica | Onde está | Estado |
| --- | --- | --- |
| Título (até 60 caracteres) | `textos/makerworld.md` | texto pronto para colar |
| Descrição (PT e EN) | `textos/makerworld.md` | texto pronto para colar |
| Fotos reais da maquete | `campo/prototipo/` | foto da peça impressa, se existir, ou o protótipo virtual (seção 6.1) |
| Arquivos (maquete primeiro, produção depois) | `fabricacao/maquete/` e demais pastas (seção 5.2) | prontos no repositório |
| Crédito da peça baixada | `textos/makerworld.md` | pendente: autor e licença a verificar no navegador |
| Link no PDF | `campo/makerworld_link.txt` | publicado; em verificação no MakerWorld em 18/11 |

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
| Sombra parcial (totem sob copa de árvore, visto em campo em 2026-11-12) | não incluída nas perdas de 30% | pior caso a medir; um dos 2 totens visitados está nessa situação |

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
- O painel de 5 W (referência: 270 x 170 mm no Usinainfo, `capex.md`) é maior que a caixa do protótipo (200 mm de largura). Na produção a cunha solar precisa de beiral maior (o chapéu do topo cobre 270 x 172 mm no protótipo). O protótipo mantém ~3 W.
- Cuidado de eletrônica [DECIDIDO 2026-11-11]: o TP4056 aceita só 4,5-5,5 V de entrada, e um painel de 6 V em circuito aberto passa disso (daria para queimá-lo). Por isso o projeto usa **controlador solar para uma célula Li-ion: CN3791 MPPT 6 V** (alternativa: CN3065), no lugar do TP4056. O CN3791 carrega só 1 célula (ou 2 em paralelo, que contam como 1) e não serve para LiFePO4 nem para pacote em série. Fica na caixa da unidade superior, no topo do totem (ver `redesign.md`).
- **Sombra:** um dos totens fica sob copa de árvore. Com sombra parcial no painel, a geração cai além dos 30% assumidos (valor não medido); nesses pontos vale o painel de 5 W ou o cenário Wi-Fi com LED reduzido. O painel fica no alto do totem (a partir de ~2,4 m), o que ajuda a sair da sombra baixa, mas não da copa.
- Esses números devem ser medidos em bancada com um multímetro (corrente média em sono, em atualização e com LED) antes de dimensionar a produção.


## 10. Apêndice B: CAPEX e OPEX


Consulta em 2026-11-11 em lojas brasileiras (WebSearch/WebFetch). FilipeFlop hoje redireciona para MakerHero (www.filipeflop.com responde 301 para www.makerhero.com). Páginas de busca da MakerHero e do Mercado Livre responderam 403 à leitura automática, e a Eletrogate e a Usinainfo só abriram por links de produto. Por isso vários itens ficam como ESTIMATIVA ou NÃO CONFIRMADO. Os itens novos do redesign de 2026-11-12 (barras roscadas M6, porcas, arruelas, EVA, MDF da placa de rota) não foram cotados: são ESTIMATIVA. Preço de loja muda; confirmar antes de comprar.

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
| Chapa MDF/acrílico 3 mm (laser) | 400 x 300 mm; o CAD completo usa ~4 chapas (placa de rota, chapa traseira e as peças menores do chapéu, tampa, espelho e painel) | ESTIMATIVA R$ 30 por chapa, R$ 120 no total (sem cotação; usina de corte a laser cobra à parte) | n/d |
| Placa de rota (MDF 3 mm, 300 x 400 mm, gravada) | substitui a folha de papel; já contada nas ~4 chapas acima | ESTIMATIVA: custo é o da chapa + ~19 min de laser | n/d |
| Filamento PETG | ~602 g com quantidades do `fabricacao/LEIA-ME.txt` (~24 h de impressão, CAD completo); a maquete 1:10 fabricada (peça única) usa ~39 g | ESTIMATIVA R$ 100-150 (1 carretel de 1 kg a R$ 100-150/kg; sem cotação). Não há mais TPU: o calço foi descartado | n/d |
| Fixação sem furar: 8 barras roscadas M6x110 (4 por unidade), 16 porcas M6, 16 arruelas largas M6, EVA antiderrapante 2 mm | substitui cinta/abraçadeira e calço | NÃO COTADO. ESTIMATIVA R$ 40-80 (protótipo, aço zincado); inox e porca antifurto na produção: ESTIMATIVA R$ 120 | n/d |
| Parafusos M3, porcas M3 (incl. baixas), arruelas, insertos | kit | ESTIMATIVA R$ 25 (protótipo); R$ 60 (produção, com antifurto) | n/d |
| Módulo LTE SIM7600 | Cat-4 | NÃO ENCONTRADO em R$. Referência fora do Brasil: EUR 84,90 (Botnroll). ESTIMATIVA R$ 400-500 | https://botnroll.com/pt/gsm/5313-m-dulo-comunica-es-cat4-sim7600g-h-4g-150mbps-50mbps-e-posicionamento-gnss-dfrobot-tel0162.html |

### 3. Total

**Maquete 1:10 (a única peça fabricada, `maquete_completa.stl`): R$ 100 a R$ 150 (ESTIMATIVA, sem cotação, sem frete).** Não leva eletrônica real: display, caixa de eletrônica, LED/PIR e espelho são parte da peça impressa em escala. Soma: filamento PETG/PLA ~39 g, com compra mínima de 1 carretel de 1 kg (R$ 100-150), do qual a maquete consome ~4% (~R$ 4-6). Se o filamento já existir, só o consumo conta (~R$ 4-6 no total). Kit, chapas a laser, pinos e cola não entram: não são fabricados. Tempo: ~2 h 47 min (ESTIMATIVA).

Os valores abaixo são do projeto **em tamanho real** (arquivos de produção, não fabricados agora).

**Protótipo funcional em tamanho real (2 unidades, Wi-Fi, sem LTE, sem frete): R$ 1.045 a R$ 1.530 (ESTIMATIVA; não fabricado agora).** Soma: painel 60-90; ESP32 68; e-paper 450-750; controlador CN3791 25-45; bateria 15-30; fiação e eletroduto 20-30; PIR 12; LED 10; espelho 100-120; chapas laser (inclui a placa de rota) 120; filamento 100-150; barras M6, porcas, arruelas e EVA 40-80; parafusos M3 25. O e-paper responde por 43-49% do total e a impressão 3D por ~10% (antes ~28%: o calço de TPU e a abraçadeira saíram). Com LTE: +R$ 400-500 (ESTIMATIVA).

**Produção (lote de 100, sem LTE): R$ 450 a R$ 700 por unidade (ESTIMATIVA de baixa confiança, sem cotação).** Premissas: e-paper em atacado (R$ 250-400), policarbonato e parafuso antifurto (+R$ 100), restante como no protótipo com desconto de escala. O chapéu de alumínio dobrado em U e as chapas de leitura em alumínio ou policarbonato não foram cotados (fora da faixa). Com LTE e painel de 5 W: +R$ 250-400.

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
- Maquete 1:10 (peça fabricada `maquete_completa.stl`): [fabricacao/maquete](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/maquete)
- Impressão 3D (produção, tamanho real, não fabricada): https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/impressao_3d
- Corte a laser (produção, tamanho real, não fabricada): https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/laser
- CAD paramétrico (Python): https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/cad
- MVP do Zonari: https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net
- MakerWorld: https://makerworld.com/pt/models/3636256-solar-totem-module-for-bus-stops-zonari
- API Olho Vivo (SPTrans): https://www.sptrans.com.br/desenvolvedores/

### Apêndice C: Especificação de fabricação (gerada pelo CAD)

```
MAQUETE 1:10 - Zonari (Maker Lab): a PECA FABRICADA e maquete_completa.stl (peca unica impressa em 3D). Gerado por cad/gerar.py; NAO editar a mao.

ESCALA 0.1 (1:10). Medidas e espacamentos reais x 0.1. TOTEM ENCURTADO: removido o trecho 0.10 a 1.30 m (120 mm na maquete); sobra um toco de 10 mm marcado por um FRISO (ranhura) e a base plana 60 x 40 x 3 mm.
Do sanduiche para cima tudo em escala e com as distancias reais. Altura final da maquete: ~137 mm (totem 120 mm + conjunto superior). Totem macico, icones (onibus, cadeirante) em relevo de 0,4 mm.

PECA FABRICADA (unica): MAQUETE_COMPLETA.STL, impressa em 3D (versao totalmente 3D do totem finalizado, tudo fundido, chapas inclusas; imprimir com SUPORTE):
  maquete_completa.stl: 60.0 x 50.8 x 140.5 mm | 36.3 cm3 | ~2 h 47 min, ~39 g (ESTIMATIVA +-40%)
A atividade aceita um unico processo de fabricacao (impressao 3D ou laser); a equipe usa so a impressao 3D.

ARQUIVOS OPCIONAIS (publicados para reproducao/montagem; NAO sao fabricados nesta entrega):
  Kit de pecas 3D (PETG/PLA, 0,12 mm, bico 0,4, 2 perimetros; detalhe minimo 0,8 mm):
  totem_maq.stl: 60.0 x 40.0 x 123.0 mm | 27.1 cm3 | ~1 h 54 min, ~29 g (ESTIMATIVA +-40%)
  display_maq.stl: 16.0 x 22.0 x 6.0 mm | 1.7 cm3 | ~0 h 07 min, ~2 g (ESTIMATIVA +-40%)
  eletronica_maq.stl: 13.4 x 18.6 x 15.8 mm | 1.5 cm3 | ~0 h 07 min, ~2 g (ESTIMATIVA +-40%)
  led_pir_maq.stl: 4.0 x 7.0 x 3.6 mm | 0.1 cm3 | ~0 h 00 min, ~0 g (ESTIMATIVA +-40%)
  espelho_maq.stl: 11.0 x 19.1 x 24.9 mm | 0.5 cm3 | ~0 h 02 min, ~1 g (ESTIMATIVA +-40%)
  Orientacao ja nos STL: display_maq com a janela para cima (sem suporte); eletronica_maq e espelho_maq com SUPORTE (cunha solar; aro do espelho); led_pir_maq com a cupula para cima.
  Chapas a laser opcionais, espessura 1.5 mm (acrilico, MDF ou papelao ~1-1,5 mm; area util 400x300; gravar primeiro, cortar depois):
    placa_rota_maq.dxf/.svg: 32.0 x 40.0 mm | corte 143 mm, gravacao 108.6 mm2 | ~5 min
    chapa_traseira_maq.dxf/.svg: 32.0 x 40.0 mm | corte 143 mm, gravacao 20.0 mm2 | ~5 min
    chapeu_topo_maq.dxf/.svg: 27.0 x 17.9 mm | corte 89 mm, gravacao 0.0 mm2 | ~5 min
    chapa_vertical_topo_maq.dxf/.svg: 32.0 x 10.5 mm | corte 88 mm, gravacao 0.0 mm2 | ~5 min | CORTAR 2x (frente e tras)
    teste_encaixe_maq.dxf/.svg: 23.0 x 7.5 mm | corte 68 mm, gravacao 0.0 mm2 | ~5 min

TEMPOS (ESTIMATIVAS): FABRICADO: maquete_completa ~2 h 47 min (~39 g). Opcionais, nao fabricados: kit 3D ~2 h 10 min (~33 g) | chapas a laser ~26 min (com 2 chapas verticais e 5 min de preparo por arquivo).

PINOS: 8x arame/clipe de O1 mm cortado a 13 mm (substitui as barras M6x110); furos O1.2 mm a +-14 mm do eixo, FORA da secao do totem (+-13 mm), a 1.4 mm da borda da chapa. Dobrar as pontas com alicate ou usar uma gota de cola.
Chapas: a maquete usa 32 mm de largura (real 300 mm x 1:10 = 30 mm, alargada para o pino ficar com >= 1 mm de borda). Texto da placa de rota: altura >= 1.5 mm (o real escalado ficaria em ~1,05-1,4 mm; aumentado e empilhado numero/destino).
Folga de EVA (0.2 mm) entre chapas e totem ja esta no CAD; na maquete e a folga do pino. Linguetas e rasgos derivam da espessura da chapa.

MONTAGEM DO KIT (opcional, so para quem reproduzir; a peca fabricada ja vem montada):
  1) Cortar teste_encaixe_maq: a lingueta deve entrar no rasgo sem forcar e o arame passar no furo; ajustar CHAPA_MAQUETE_E se preciso.
  2) Imprimir o kit e cortar as chapas; colar display, led_pir, eletronica e espelho; encaixar as chapas verticais no chapeu, vestir no totem_maq e passar os pinos.
  3) Conferir: icones livres, placa de rota na zona da folha, conjunto superior acima dos icones, centro da tela a 30 mm da base da maquete (1,50 m real menos o trecho removido).

FOTOS (salvar em campo/prototipo/, opcionais: a impressao pelo aluno foi dispensada): maquete_completa.jpg (a peca fabricada), no_totem.jpg (maquete ao lado da foto do totem).

PROTOTIPO VIRTUAL [DECIDIDO 2026-11-17]: A impressao pelo aluno foi dispensada pelo professor (2026-11-17): a entrega e o arquivo maquete_completa.stl; o Maker Lab imprime conforme a disponibilidade. A mesma maquete, colorida e com simulacao do display, fica em prototipo_virtual/prototipo_virtual.html (abre por duplo clique, offline).
```

### Apêndice C.2: Produção em tamanho real (não fabricada)

```
FABRICACAO - Zonari (Maker Lab). Gerado por cad/gerar.py; NAO editar a mao.

Totem retangular oco: 250 x 66 x 2400 mm, parede 2 (MEDIDO COM TRENA 2026-11-16; faixa suportada 220-260 x 60-80). Nao se fura o totem.
Fixacao [DECIDIDO 2026-11-12]: SANDUICHE de chapas a laser (MDF 3 mm) mais largas que o totem (300 mm), prensadas por 4 barras roscadas M6x110 por unidade, que passam pelos lados (a +-140 mm do eixo, fora da secao maxima 260); EVA 2 mm na face de dentro.
Face frontal: icones intactos (cadeirante centro 1970, onibus centro 2200, topo 2290); zona proibida a pecas: 1350-2300 mm, exceto a placa de rota.
Unidade de LEITURA: sanduiche z 1350-1750 (placa_rota na FRENTE, gravada, no lugar da folha; chapa_traseira na face TRASEIRA carrega a caixa); tela centro 1500 mm.
Unidade SUPERIOR ("chapeu"): chapeu_topo (horizontal, sobre o topo 2400) + 2 chapa_vertical_topo (z 2310-2400, U invertido, linguetas nos rasgos do chapeu); pilha 2372-2562 (LED/PIR sob a aba, espelho a 2372 mm, painel solar a 23 graus como telhado).
PRODUCAO: o chapeu + chapas verticais viram UMA chapa de aluminio dobrada em U (o laser/MDF e a versao de prototipo); chapas de leitura em aluminio ou policarbonato. Eletroduto metalico D20 pela face traseira liga as duas unidades (so representado nos renders).

==============================================================================
PRODUCAO EM TAMANHO REAL (painel + moldura + placa de rota): NAO e o fabricado agora. FABRICADO AGORA = MAQUETE 1:10: ver fabricacao/maquete/LEIA-ME.txt.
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
  placa_rota.dxf/.svg: 400.0 x 300.0 mm | corte 1390 mm, gravacao 6737 mm2 | ~19 min girada 90 graus para caber
  PECA DE TESTE (cortar ANTES): canto do painel + 3 linhas de gravacao + quadrado de 20 mm para medir o kerf
  teste_encaixe.dxf/.svg: 61.0 x 20.0 mm | corte 187 mm, gravacao 34 mm2 | ~5 min 

  TEMPO DO GRUPO (tamanho real): impressao ~1 h 38 min + laser ~27 min (ESTIMATIVAS).

ENCAIXE (so as 2 pecas, sem caixa): o painel de 3 mm assenta no rebaixo da moldura (200.6 x 140.6 mm = painel + folga 0.3 mm por lado; profundidade 4.3 mm). A tela gravada aparece pela janela 163.2 x 97.92 mm.
  Os 4 furos M3 (passagem 3.5 no painel e na moldura) estao alinhados (mesmos pinos: +-92 x +-62 mm). Prototipo isolado: 4x M3x10 ESCAREADO (escareado 90 graus no piso, cabeca rente) + arruela + porca M3; na caixa: 4x M3x16.
  Fotografar: montado de frente (tela gravada na janela) e separado (moldura por tras + painel).

==============================================================================
CAD COMPLETO (OPCIONAL) - restante das unidades; STL/DXF gerados, nada precisa ser fabricado.
==============================================================================

IMPRESSAO 3D (impressao_3d/*.stl): so as caixas e acessorios; a fixacao e toda a laser (sanduiche).
Folga de encaixe: 0.3 mm.
 UNIDADE DE LEITURA:
  caixa_display.stl: 140.0 x 200.0 x 40.0 mm | 226 cm3 | ~9 h 29 min, ~244 g (ESTIMATIVA +-40%)
      material: PETG (ou ASA, externa) | 4 paredes, 25% (reforcada) | sem suporte (frente para cima); passagem do cabo flat em ponte curta
 UNIDADE SUPERIOR:
  caixa_eletronica.stl: 90.0 x 120.0 x 45.0 mm | 96 cm3 | ~4 h 02 min, ~104 g (ESTIMATIVA +-40%)
      material: PETG (ou ASA, externa) | 3 paredes, 20% | sem suporte (frente para cima)
  suporte_solar_inclinado.stl: 134.4 x 186.0 x 69.0 mm | 105 cm3 | ~4 h 51 min, ~114 g (ESTIMATIVA +-40%)
      material: PETG (ou ASA, externa) | 3 paredes, 20% | SUPORTE sob o teto inclinado de 23 graus (arvore, so toca a peca)
  alojamento_led_pir.stl: 40.0 x 90.0 x 28.0 mm | 21 cm3 | ~0 h 58 min, ~23 g (ESTIMATIVA +-40%)
      material: PETG (ou ASA, externa) | 3 paredes, 20% | SUPORTE sob a aba de fixacao (ou imprimir de ponta-cabeca)
  moldura_espelho.stl: 109.1 x 188.8 x 240.5 mm | 71 cm3 | ~3 h 15 min, ~76 g (ESTIMATIVA +-40%)
      material: PETG (ou ASA, externa) | 4 paredes, 30% | SUPORTE sob o aro e o braco (aro inclinado 18 graus + giro 25 graus)
  Total CAD completo (grupo acima + restante, com quantidades): ~24 h e ~602 g de filamento (ESTIMATIVA).

Sanduiche: as chapas cobrem L 220-260 e as barras de 110 mm cobrem P 60-80 (EVA 2 mm + chapas 3 mm + arruela + porca); ajustar o aperto das porcas, nao a chapa.
Outro totem da rede com secao diferente: ajustar TOTEM_L/TOTEM_P em parametros.py (dentro da faixa suportada) e rodar gerar.py.

LASER (CAD completo):
  chapa_traseira.dxf/.svg: 400.0 x 300.0 mm | corte 1390 mm, gravacao 0 mm2 | ~7 min girada 90 graus para caber
  tampa_eletronica.dxf/.svg: 120.0 x 90.0 mm | corte 415 mm, gravacao 0 mm2 | ~6 min 
  chapeu_topo.dxf/.svg: 270.0 x 162.0 mm | corte 859 mm, gravacao 0 mm2 | ~6 min 
  chapa_vertical_topo.dxf/.svg: 300.0 x 93.0 mm | corte 792 mm, gravacao 0 mm2 | ~6 min  | CORTAR 2x (frente e tras)
  espelho_disco.dxf/.svg: 180.0 x 180.0 mm | corte 565 mm, gravacao 366 mm2 | ~7 min 
  Total de laser do CAD completo (grupo acima + restante, com quantidades): ~66 min (ESTIMATIVA; cada chapa tem ~5 min de preparo).
Convencao: VERMELHO = CORTE (DXF layer CORTE cor 1; SVG stroke #ff0000)
           PRETO    = GRAVACAO (DXF layer GRAVACAO cor 7; SVG fill #000000). No DXF a gravacao sao contornos: preencher (fill) no software.
Unidades mm. Texto convertido em curvas (sem fonte).

Parafusos e ferragens (CAD completo):
  SANDUICHE (fixacao sem furar o totem): 8x barra roscada M6 de 110 mm (4 na leitura + 4 no topo; inox, producao: porca ANTIFURTO/trava) | 16x porca M6 | 16x arruela larga M6 (Ø18) | tira de EVA/borracha antiderrapante 2 mm (comprar; 2 tiras por chapa, face de dentro)
  UNIDADE DE LEITURA: M3x16, 4x (moldura + painel + pinos da caixa; producao: M3 antifurto com pino) | M3x10 + porca M3 BAIXA (DIN 439, 1.8 mm), 4x (caixa -> chapa traseira; a porca cabe na folga de 2 mm de EVA)
  UNIDADE SUPERIOR: M3x12 + porca M3, 4x (caixa eletronica -> chapeu_topo; montar na bancada, porca dentro da caixa) | M3x16, 4x (tampa -> pinos) | M3x12, 2x (cunha solar) | M3x12 + porca M3, 2x (alojamento LED/PIR -> aba do chapeu, porca embaixo da aba) | M3x12 + porca M3, 2x (braco do espelho)
  Insertos de latao M3 (rosca a quente, 4,0 x 5 mm) OPCIONAIS: nos pinos das caixas.
  Comprar: espelho convexo acrilico D180 mm (flecha ~10 mm) | painel solar ~3 W / 6 V (ESTIMATIVA 170x130x3 mm: confirmar) | e-ink 7,5 pol Waveshare + driver | eletroduto metalico D20 mm.

Unidade de leitura (producao): caixa reforcada (parede 3.2 mm), e-ink no rebaixo da placa-suporte, janela de policarbonato 6 mm no lugar do painel de laser, parafusos antifurto; sem bateria nem eletronica exposta. Cabo entra pelo prensa-cabo lateral +Y (D12).
Unidade superior: caixa eletronica 120x90x45 mm (ESP32, controlador solar, 18650) fechada pela tampa a laser; cunha solar 23 graus (latitude de SP), face para o norte, painel ~3 W / 6 V colado no bolsao.
Espelho: D180 mm, aro inclinado 18 graus PARA BAIXO e girado 25 graus para fora do totem: quem espera sob a unidade (olhos ~1,6 m) enxerga a calcada atras/esquina.
Producao: policarbonato anti-impacto, parafuso antifurto.
```
