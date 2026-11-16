# Diagnóstico: ponto de ônibus de bairro em São Paulo

## 1. Objeto escolhido

O objeto é o **totem de identificação do ponto de ônibus da SPTrans**, visto em campo em 2026-11-12 na R. Cardoso de Almeida (folha "R. Cardoso de Almeida, nº 414", de 14/05/2026; fotos de 2 totens). É um **perfil metálico retangular oco, marrom, independente, chumbado no piso** (sem flange visível, topo reto e aberto). Não é poste nem placa presa em poste. Na face frontal têm a folha de rotas de papel (centro ~1,6 m), o ícone de cadeirante (~1,97 m) e o ícone de ônibus (~2,20 m). Ali passam as linhas 175P/10 Ana Rosa, 875A/10 Perdizes, 875P/10 Metrô Ana Rosa e 975A/10 Metrô Ana Rosa. Não há abrigo, luz própria nem previsão de chegada. O GeoSampa descreve a parada como espaço demarcado por totem ou cobertura (fonte: base GeoSampa "Pontos de ônibus", https://metadados.geosampa.prefeitura.sp.gov.br/geonetwork/srv/api/records/6f855861-ad76-4905-b3e4-93203ed05b2c).

**Problemas vistos no campo.** A folha de rotas é de papel colado: vulnerável a chuva e a arranque. Sob o ícone do totem há adesivo arrancado e cola raspada (`campo/adesivo_arrancado.jpg`). Um dos 2 totens fica sob copa de árvore, o que dá sombra parcial a um painel solar.

## 2. Qual é a falha

1. **Sem informação de chegada.** A informação existe online (app/site Olho Vivo, http://olhovivo.sptrans.com.br/), mas não no ponto. Quem não tem celular, plano de dados ou bateria não tem como saber.
2. **Sem luz própria e sem visibilidade.** A pessoa espera no escuro, sem ver quem se aproxima por trás ou pela esquina.
3. **Sem abrigo.** Sol e chuva. O programa municipal de 2 mil novos abrigos (maio/2026) é a resposta oficial, mas não cita previsão de chegada (fonte: https://diariodotransporte.com.br/2026/05/22/cidade-de-sao-paulo-tera-dois-mil-abrigos-de-onibus-onde-nao-havia-cobertura/).
4. **Painel de previsão é piloto.** O "Itinerário Digital" tem painéis com previsão em tempo real em 12 pontos (2025; dados Cittamobi/SPTrans, GPS a cada 30 s). Não foi encontrada expansão planejada (fontes: https://prefeitura.sp.gov.br/web/obras/w/itiner%C3%A1rio-digital-leva-inova%C3%A7%C3%A3o-e-acessibilidade-%C3%A0s-paradas-de-%C3%B4nibus-de-s%C3%A3o-paulo e https://diariodotransporte.com.br/2025/11/20/sptrans-mostra-na-arena-antp-como-a-virada-digital-deve-reorganizar-o-transporte-por-onibus-em-sao-paulo/).
5. **Não há dado público de quantos pontos têm só o totem, nem de iluminação por ponto.** Não foi encontrado número oficial atualizado (a licitação de 2020 previa 4,8 mil abrigos e 500 totens para mais de 4 mil endereços de parada; https://diariodotransporte.com.br/2020/07/28/sptrans-abre-licitacao-para-instalacao-e-reforma-de-pontos-e-abrigos-de-onibus/).

## 3. Quem é afetado

| Perfil | O que sofre | Dado (fonte) |
| --- | --- | --- |
| Quem espera ônibus em SP | Espera longa e sem previsão | Espera média de 24 min em 2024, 3 min a mais que em 2023; 27 min na zona leste (Rede Nossa São Paulo, Viver em SP 2024; relatório: https://nossasaopaulo.org.br/wp-content/uploads/2019/01/Viver-em-SP-2024_Mobilidade_resumida.pdf; número lido em notícia, confirmar no PDF) |
| Mulheres | Assédio e violência no deslocamento | 97% já sofreram assédio em transporte (2019, 1.081 mulheres; amostra não probabilística, patrocinada por empresa de aplicativo; https://agenciabrasil.ebc.com.br/direitos-humanos/noticia/2019-06/pesquisa-mostra-que-97-das-mulheres-sofreram-assedio-em-transporte). Pesquisa de 2024 (mais de 4 mil mulheres): 71% relatam violência ao se deslocar; entre as vítimas, 45% dizem que foi no ônibus (resumo em https://pt.org.br/transporte-ameaca-de-assalto-estupro-sequestro-e-importunacao-assustam-brasileiras/; confirmar no relatório original) |
| Trabalhadores de turno | Esperam à noite/madrugada sem previsão | ESTIMATIVA: principal público do painel |
| Idosos e pessoas com deficiência | Sem abrigo; folha de rotas de papel pequena e vulnerável | Abrigos novos são a resposta oficial (fonte acima) |
| Quem não tem smartphone ou dados | Dependem da informação física | Percentual em SP: não encontrado |
| Moradores de periferia | Espera maior, menos cobertura | 27 min na zona leste (fonte acima); cobertura de abrigo/painel por bairro: não encontrada |

Limite dos dados: não há índice de crime por ponto de ônibus publicado pela SSP. Esse cruzamento é o que o Zonari faz (BOs + relatos por hexágono H3).

## 4. Contexto visual (Street View)

O diagnóstico usa uma visita de dia (2026-11-12), sem visita noturna nem entrevistas. A situação noturna é inferida dos dados públicos acima e do Street View de paradas de bairro (busca: https://www.google.com/maps/search/ponto+de+onibus+sao+paulo; referências adicionais em `pesquisa/referencias_visuais.md`). Cada print de Street View usado deve citar o endereço e a data da imagem. As fotos de campo de dia estão na seção 5.

## 5. Fotos de campo (dia) e medidas (croqui)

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
