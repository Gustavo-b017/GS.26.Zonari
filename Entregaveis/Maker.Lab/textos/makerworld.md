# Publicação no MakerWorld: texto pronto para colar

Cole cada campo na página de upload. Itens marcados PENDENTE só fecham com o protótipo fabricado e a verificação da peça baixada. O link público final vai em `campo/makerworld_link.txt` (uma linha, começando com `https://`); depois rode `python gerar.py` em `relatorio/` para o PDF incluir o link.

## Título (até 60 caracteres)

`Módulo solar de totem para ponto de ônibus (Zonari)` (51 caracteres)

Alternativa em inglês (55): `Solar totem module for bus stops: info, light, mirror`

## Descrição curta (PT, para o resumo do modelo)

Duas unidades presas ao totem do ponto de ônibus, sem furar: placa de rota durável e previsão de chegada em e-ink a 1,50 m e, no topo, painel solar, luz com sensor de presença e espelho convexo.

## Descrição longa (PT)

**Problema.** Pontos de ônibus de bairro em São Paulo costumam ter só o totem da SPTrans com uma folha de rotas de papel que descasca: sem previsão de chegada, sem luz e sem ver quem se aproxima por trás. A espera média na cidade é de 24 min (27 min na zona leste; Rede Nossa São Paulo, 2024). Quem não tem celular, idosos, pessoas com baixa visão, cadeirantes e mulheres que esperam à noite são os mais afetados.

**Solução.** O módulo prende no totem existente (perfil retangular oco, ~240 x 90 mm, ~2,4 m; medidas por foto, ESTIMATIVA), sem furar e sem obra, em duas unidades ligadas por cabo em eletroduto metálico. Cada unidade é um sanduíche de chapas a laser prensado por barras roscadas M6 que passam pelos lados do totem.
- Unidade de leitura: placa de rota em MDF gravado a laser na frente (no lugar da folha de papel) e, atrás, caixa reforçada com display e-ink de 7,5" (centro da tela a ~1,50 m) com a previsão do próximo ônibus (API Olho Vivo da SPTrans).
- Unidade superior ("chapéu" no topo do totem, a partir de ~2,37 m): painel solar inclinado a 23° (latitude de SP), caixa de eletrônica e bateria, LED com sensor de presença e espelho convexo de Ø180 mm.
A solução é passiva: sem app e sem QR code.

**O que está neste modelo.** O kit mínimo, que forma o protótipo da unidade de leitura: `painel_frontal_tela` e `placa_rota` (corte e gravação a laser), `moldura_display` (impressão 3D), mais uma peça de teste de encaixe. O CAD completo (chapa traseira, chapéu e chapas verticais do topo, caixas, cunha solar, alojamento do LED, moldura do espelho, tampa e disco do espelho) vai como arquivos opcionais. No protótipo o display é simulado, gravado a laser; a versão funcional usa ESP32 e e-ink.

**Medidas.** O modelo é paramétrico (Python): troque a largura, a profundidade e a altura do totem (`TOTEM_L/P/A`) em `cad/parametros.py` e rode `gerar.py`. Os valores atuais são estimativas por foto (a largura precisa de trena). Tempos e massas de impressão são estimativas por volume (erro de ~40%).

Código e documentação: https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab
Projeto da Global Solution FIAP 2026 (CitizenTech), parte do Zonari, mapa de atenção por hexágono para quem anda a pé em SP: https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net
ODS 11 (metas 11.2 e 11.7), 7 (7.2), 16 (16.1) e 5 (5.2). Créditos: seção "Crédito e remix" abaixo.

## Description (EN)

Module for the standalone metal totem of São Paulo bus stops, clamped on without drilling (laser-cut plate sandwich held by M6 threaded rods). Reading unit: a durable engraved route plate replaces the peeling paper sheet; a 7.5" e-ink display on the back (screen center at ~1.5 m) shows next-bus predictions (SPTrans Olho Vivo API). Upper unit on top of the totem: 23-degree solar panel, electronics box, PIR-activated LED and a convex mirror (180 mm). No civil works, no app, no QR code. Parametric CAD (Python) generates STL for FDM printing and DXF/SVG for laser cutting. The minimum kit (laser-cut front panel + engraved route plate + printed display bezel + a fit-test piece) is the prototype of the reading unit; the display is a laser-engraved mock-up. Part of the Zonari project (FIAP Global Solution 2026).

## Tags

bus stop, ponto de ônibus, totem, solar, e-ink, ESP32, urban, smart city, public space, laser cut, citizen tech, São Paulo, accessibility

## Arquivos a subir (kit mínimo primeiro)

Pasta no GitHub: https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/kit_minimo

1. **Kit mínimo** (`fabricacao/kit_minimo/`): `moldura_display.stl` e `moldura_display.3mf` (impressão 3D); `painel_frontal_tela.dxf` e `.svg` e `placa_rota.dxf` e `.svg` (laser); `teste_encaixe.stl`, `teste_encaixe.dxf` e `.svg` (peça de teste); `LEIA-ME.txt` (parâmetros de laser e impressão); `../folha_fabricacao.pdf` (1 página para o laboratório). PENDENTE: confirmar que os arquivos existem na pasta antes de subir.
2. **CAD completo (opcional)** em `fabricacao/impressao_3d/` (7 STL, inclui `teste_encaixe`: `caixa_display`, `caixa_eletronica`, `suporte_solar_inclinado`, `alojamento_led_pir`, `moldura_espelho`, `moldura_display`) e `fabricacao/laser/` (8 peças em DXF e SVG, inclui `teste_encaixe`, `painel_frontal_tela` e `placa_rota`: `chapa_traseira`, `tampa_eletronica`, `chapeu_topo`, `chapa_vertical_topo` (cortar 2x), `espelho_disco`).
3. Guia de montagem: `fabricacao/LEIA-ME.txt` e `renders/explodida.png`.

## Fotos

- Capa: foto real do protótipo montado, de `campo/prototipo/montado.jpg` (não usar print do slicer nem render; o MakerWorld exige foto real para licença CC0 e recomenda para todas).
- Em seguida: `laser.jpg`, `impressao_3d.jpg` e, se existir, `no_poste.jpg`.
- Imagens secundárias: `renders/lado_a_lado.png` (original e redesign), `renders/redesign_traseira.png` e `renders/kit_minimo.png`.

## Instruções de impressão e corte

- **Impressão (FDM, Bambu Lab, cubo máximo 250 mm):** `moldura_display` em PETG preto fosco, 0,2 mm, 3 paredes, 25% de preenchimento, sem suporte (piso frontal na mesa, aro para cima). Tempo ~1 h 38 min e ~42 g (estimativa por volume, ±40%). Se faltar tempo: 0,28 mm e 2 paredes (~30% menos tempo). Folga de encaixe de 0,3 mm. Parâmetros finais: `kit_minimo/LEIA-ME.txt`.
- **Corte a laser:** MDF ou acrílico de 3 mm, área útil 400 x 300 mm. Vermelho = corte, preto = gravação. Gravar primeiro, cortar depois. `painel_frontal_tela` leva ~9 min e `placa_rota` (400 x 300 mm, girada 90° na mesa) ~19 min (estimativas).
- **Teste primeiro:** imprimir e cortar `teste_encaixe`, medir, ajustar a folga se preciso e só então fabricar as peças reais.
- **Montagem do kit:** painel de 3 mm no rebaixo da moldura, preso por 4x M3x10 escareado (furos Ø3,5, escareado 90°) + arruela + porca, nos furos alinhados (detalhes no `LEIA-ME.txt` do kit).
- **CAD completo (opcional):** ~24 h de impressão e ~602 g de filamento (estimativa) e ~66 min de laser; suporte na cunha solar, na moldura do espelho e sob a aba do alojamento LED/PIR. Fixação no totem: 8 barras roscadas M6x130, 16 porcas e 16 arruelas M6 e EVA de 2 mm; na produção, porca antifurto. Cobre totens de 220 a 260 mm de largura e 80 a 100 mm de profundidade.
- **Eletrônica (opcional):** ESP32, e-ink Waveshare 7,5", PIR HC-SR501, LED 1 W, controlador solar CN3791 MPPT 6 V (o TP4056 não aceita painel de 6 V) e bateria 18650. O token da API Olho Vivo fica fora do repositório.

## Crédito e remix (peça baixada, bônus +0,5)

Regra do bônus: a peça baixada precisa ter função real no projeto, creditada com link; a parte principal do redesign é da equipe. Hoje nenhuma peça baixada está integrada. Candidatos (autor e licença PENDENTES: o MakerWorld bloqueou a leitura automática, HTTP 403; abrir no navegador, conferir a licença e a furação):

| Candidato | Link | Uso possível |
| --- | --- | --- |
| Solar panel pole mount, poste de 48 mm (ID 2682685) | https://makerworld.com/models/2682685 | Referência de fixação em poste |
| Meshtastic / MeshCore Solar Panel Bracket & Mount (ID 2579223) | https://makerworld.com/models/2579223 | Suporte articulado de painel |
| Meshtastic Node Solar Station (ID 1570539) | https://makerworld.com/models/1570539 | Suportes de painel de 25° |
| SenseCAP Solar Node P1 mount (ID 2812768) | https://makerworld.com/models/2812768 | Fixação em tubo ou poste com abraçadeira |

Texto de crédito (preencher e colar na descrição): "Peça `<nome>` de `<autor>`, `<link>`, licença `<licença>`, usada como `<função no módulo>`. Restante do projeto: equipe Zonari." Se a peça for base de uma peça nova, publicar como "Remix" e creditar o autor original. Copiar o mesmo crédito para a seção 8 do PDF.

## Passo a passo de publicação

1. Fabricar o kit mínimo e tirar as fotos reais (`campo/prototipo/`).
2. Entrar em https://makerworld.com com conta Bambu Lab.
3. Escolher "Upload"; subir `moldura_display.stl` (e o `.3mf`) e depois os demais STL; DXF, SVG e PDF vão como anexos.
4. Colar título, descrição (PT e EN) e tags; escolher a categoria (por exemplo "Home/Outdoor").
5. Subir as fotos (capa primeiro) e escolher a licença explicitamente.
6. Se usou peça de terceiros, marcar "Remix" e colar o crédito com o link.
7. Conferir a visibilidade (pública) e publicar.
8. **Copiar o link público do modelo e colar em `campo/makerworld_link.txt`** (uma linha). Rodar `python gerar.py` em `relatorio/`; o link aparece na capa, na seção 1 e na seção 8 do PDF.

Fonte das regras: https://wiki.bambulab.com/en/makerworld/tutorials/how-to-upload-models e https://makerworld.com/community-guidelines
