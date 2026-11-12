# Diagnóstico: ponto de ônibus de bairro em São Paulo

## 1. Objeto escolhido

O objeto é o **ponto de ônibus de bairro da SPTrans que só tem a placa/totem de identificação presa no poste**: sem abrigo, sem luz própria e sem informação de quando o ônibus chega. O conjunto real é uma chapa metálica fixada com fitas ou abraçadeiras em um poste (concreto, metálico ou madeira, conforme a concessionária de energia). O GeoSampa descreve a parada como espaço demarcado por totem ou cobertura (fonte: base GeoSampa "Pontos de ônibus", https://metadados.geosampa.prefeitura.sp.gov.br/geonetwork/srv/api/records/6f855861-ad76-4905-b3e4-93203ed05b2c).

## 2. Qual é a falha

1. **Sem informação de chegada.** A informação existe online (app/site Olho Vivo, http://olhovivo.sptrans.com.br/), mas não no poste. Quem não tem celular, plano de dados ou bateria não tem como saber.
2. **Sem luz própria e sem visibilidade.** A pessoa espera no escuro, sem ver quem se aproxima por trás ou pela esquina.
3. **Sem abrigo.** Sol e chuva. O programa municipal de 2 mil novos abrigos (maio/2026) é a resposta oficial, mas não cita previsão de chegada (fonte: https://diariodotransporte.com.br/2026/05/22/cidade-de-sao-paulo-tera-dois-mil-abrigos-de-onibus-onde-nao-havia-cobertura/).
4. **Painel de previsão é piloto.** O "Itinerário Digital" tem painéis com previsão em tempo real em 12 pontos (2025; dados Cittamobi/SPTrans, GPS a cada 30 s). Não foi encontrada expansão planejada (fontes: https://prefeitura.sp.gov.br/web/obras/w/itiner%C3%A1rio-digital-leva-inova%C3%A7%C3%A3o-e-acessibilidade-%C3%A0s-paradas-de-%C3%B4nibus-de-s%C3%A3o-paulo e https://diariodotransporte.com.br/2025/11/20/sptrans-mostra-na-arena-antp-como-a-virada-digital-deve-reorganizar-o-transporte-por-onibus-em-sao-paulo/).
5. **Não há dado público de quantos pontos têm só placa, nem de iluminação por ponto.** Não foi encontrado número oficial atualizado (a licitação de 2020 previa 4,8 mil abrigos e 500 totens para mais de 4 mil endereços de parada; https://diariodotransporte.com.br/2020/07/28/sptrans-abre-licitacao-para-instalacao-e-reforma-de-pontos-e-abrigos-de-onibus/).

## 3. Quem é afetado

| Perfil | O que sofre | Dado (fonte) |
| --- | --- | --- |
| Quem espera ônibus em SP | Espera longa e sem previsão | Espera média de 24 min em 2024, 3 min a mais que em 2023; 27 min na zona leste (Rede Nossa São Paulo, Viver em SP 2024; relatório: https://nossasaopaulo.org.br/wp-content/uploads/2019/01/Viver-em-SP-2024_Mobilidade_resumida.pdf; número lido em notícia, confirmar no PDF) |
| Mulheres | Assédio e violência no deslocamento | 97% já sofreram assédio em transporte (2019, 1.081 mulheres; amostra não probabilística, patrocinada por empresa de aplicativo; https://agenciabrasil.ebc.com.br/direitos-humanos/noticia/2019-06/pesquisa-mostra-que-97-das-mulheres-sofreram-assedio-em-transporte). Pesquisa de 2024 (mais de 4 mil mulheres): 71% relatam violência ao se deslocar; entre as vítimas, 45% dizem que foi no ônibus (resumo em https://pt.org.br/transporte-ameaca-de-assalto-estupro-sequestro-e-importunacao-assustam-brasileiras/; confirmar no relatório original) |
| Trabalhadores de turno | Esperam à noite/madrugada sem previsão | ESTIMATIVA: principal público do painel |
| Idosos e pessoas com deficiência | Sem abrigo nem informação legível | Abrigos novos são a resposta oficial (fonte acima) |
| Quem não tem smartphone ou dados | Dependem da informação física | Percentual em SP: não encontrado |
| Moradores de periferia | Espera maior, menos cobertura | 27 min na zona leste (fonte acima); cobertura de abrigo/painel por bairro: não encontrada |

Limite dos dados: não há índice de crime por ponto de ônibus publicado pela SSP. Esse cruzamento é o que o Zonari faz (BOs + relatos por hexágono H3).

## 4. Contexto visual (Street View)

O diagnóstico não envolve visita noturna nem entrevistas. A situação noturna é inferida dos dados públicos acima e do Street View de paradas de bairro (busca: https://www.google.com/maps/search/ponto+de+onibus+sao+paulo; referências adicionais em `pesquisa/referencias_visuais.md`). Cada print de Street View usado deve citar o endereço e a data da imagem. **Foto de campo de dia: pendente (ver 'Fotos de campo' abaixo).**

## 5. Fotos de campo (dia) e medidas (croqui)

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
