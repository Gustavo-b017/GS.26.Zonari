# Publicação no MakerWorld: texto pronto para colar

Cole cada campo na página de upload. Itens marcados PENDENTE só fecham com o protótipo fabricado e a verificação da peça baixada. O link público final vai em `campo/makerworld_link.txt` (uma linha, começando com `https://`); depois rode `python gerar.py` em `relatorio/` para o PDF incluir o link.

## Título (até 60 caracteres)

`Módulo solar de totem para ponto de ônibus (Zonari)` (51 caracteres)

Alternativa em inglês (55): `Solar totem module for bus stops: info, light, mirror`

## Descrição curta (PT, para o resumo do modelo)

Duas unidades presas ao totem do ponto de ônibus, sem furar: placa de rota durável e previsão de chegada em e-ink a 1,50 m e, no topo, painel solar, luz com sensor de presença e espelho convexo.

## Descrição longa (PT)

**Problema.** Pontos de ônibus de bairro em São Paulo costumam ter só o totem da SPTrans com uma folha de rotas de papel que descasca: sem previsão de chegada, sem luz e sem ver quem se aproxima por trás. A espera média na cidade é de 24 min (27 min na zona leste; Rede Nossa São Paulo, 2024). Quem não tem celular, idosos, pessoas com baixa visão, cadeirantes e mulheres que esperam à noite são os mais afetados.

**Solução.** O módulo prende no totem existente (perfil retangular oco, 250 x 66 mm, 2,4 m; medidas com trena), sem furar e sem obra, em duas unidades ligadas por cabo em eletroduto metálico. Cada unidade é um sanduíche de chapas a laser prensado por barras roscadas M6 que passam pelos lados do totem.
- Unidade de leitura: placa de rota em MDF gravado a laser na frente (no lugar da folha de papel) e, atrás, caixa reforçada com display e-ink de 7,5" (centro da tela a ~1,50 m) com a previsão do próximo ônibus (API Olho Vivo da SPTrans).
- Unidade superior ("chapéu" no topo do totem, a partir de ~2,37 m): painel solar inclinado a 23° (latitude de SP), caixa de eletrônica e bateria, LED com sensor de presença e espelho convexo de Ø180 mm.
A solução é passiva: sem app e sem QR code.

**O que está neste modelo.** Uma **maquete 1:10** do redesign: o totem é encurtado (trecho de 0,10 a 1,30 m removido, marcado por um friso), base de 60 x 40 x 3 mm, ~138 mm de altura; do sanduíche para cima tudo em escala. A **impressão principal é a peça única `maquete_completa.stl`** (~2 h 47 min, ~39 g, com suporte), a única peça fabricada. Os demais arquivos são opcionais, para reprodução: kit de montagem (5 STL) com chapas a laser de 1,5 mm e 8 pinos de arame Ø1 mm. Fora de escala, só por limite de máquina: chapas de 32 mm, texto da placa de rota >= 1,5 mm e pinos de 15 mm. Os arquivos **em tamanho real** (painel e moldura do display, placa de rota 300 x 400 mm, chapa traseira, chapéu, caixas, cunha solar, alojamento do LED, moldura e disco do espelho) vão como **arquivos de produção, não fabricados**. O display é simulado; a versão funcional usa ESP32 e e-ink.

**Medidas.** O modelo é paramétrico (Python): troque a largura, a profundidade e a altura do totem (`TOTEM_L/P/A`) em `cad/parametros.py` e rode `gerar.py`. Os valores atuais (250 x 66 x 2.400 mm) foram medidos com trena. Tempos e massas de impressão são estimativas por volume (erro de ~40%).

Código e documentação: https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab
Projeto da Global Solution FIAP 2026 (CitizenTech), parte do Zonari, mapa de atenção por hexágono para quem anda a pé em SP: https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net
ODS 11 (metas 11.2 e 11.7), 7 (7.2), 16 (16.1) e 5 (5.2). Créditos: seção "Crédito e remix" abaixo.

## Description (EN)

Module for the standalone metal totem of São Paulo bus stops, clamped on without drilling (laser-cut plate sandwich held by M6 threaded rods). Reading unit: a durable engraved route plate replaces the peeling paper sheet; a 7.5" e-ink display on the back (screen center at ~1.5 m) shows next-bus predictions (SPTrans Olho Vivo API). Upper unit on top of the totem: 23-degree solar panel, electronics box, PIR-activated LED and a convex mirror (180 mm). No civil works, no app, no QR code. Parametric CAD (Python) generates STL for FDM printing and DXF/SVG for laser cutting. What is built is a 1:10 scale model with a shortened totem: one single 3D-printed piece, maquete_completa.stl (main print). The assembly kit (5 printed parts, 1.5 mm laser-cut plates, wire pins, fit-test piece) and the full-size STL/DXF files are optional files for reproduction, not built. The display is a mock-up. Part of the Zonari project (FIAP Global Solution 2026).

## Tags

bus stop, ponto de ônibus, totem, solar, e-ink, ESP32, urban, smart city, public space, laser cut, citizen tech, São Paulo, accessibility

## Arquivos a subir (maquete primeiro)

Pasta no GitHub: https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab/fabricacao/maquete

1. **Maquete 1:10** (`fabricacao/maquete/`): `maquete_completa.stl` (impressão principal, peça única fabricada); opcionais, não fabricados: kit com `totem_maq.stl`, `display_maq.stl`, `eletronica_maq.stl`, `led_pir_maq.stl`, `espelho_maq.stl`; chapas a laser em DXF e SVG (`placa_rota_maq`, `chapa_traseira_maq`, `chapeu_topo_maq`, `chapa_vertical_topo_maq` (cortar 2x), `teste_encaixe_maq`); `LEIA-ME.txt`; `../folha_fabricacao.pdf` (1 página da maquete). PENDENTE: confirmar que os arquivos existem na pasta antes de subir.
2. **Produção em tamanho real (arquivos opcionais, não fabricados)** em `fabricacao/impressao_3d/` (7 STL: `caixa_display`, `caixa_eletronica`, `suporte_solar_inclinado`, `alojamento_led_pir`, `moldura_espelho`, `moldura_display`, `teste_encaixe`) e `fabricacao/laser/` (8 peças em DXF e SVG: `painel_frontal_tela`, `placa_rota`, `teste_encaixe`, `chapa_traseira`, `tampa_eletronica`, `chapeu_topo`, `chapa_vertical_topo` (cortar 2x), `espelho_disco`).
3. Guia (e montagem opcional do kit): `fabricacao/maquete/LEIA-ME.txt`, `renders/maquete_explodida.png` e `renders/explodida.png` (tamanho real).

## Fotos

- Capa: foto real da maquete montada, de `campo/prototipo/maquete_completa.jpg` (não usar print do slicer nem render; o MakerWorld exige foto real para licença CC0 e recomenda para todas).
- Em seguida, se existir, `no_totem.jpg`.
- Imagens secundárias: `renders/lado_a_lado.png` (original e redesign), `renders/redesign_traseira.png`, `renders/maquete_montada.png` e `renders/maquete_kit.png` (kit opcional).

## Instruções de impressão e corte

- **Impressão (FDM, Bambu Lab):** peça única `maquete_completa` em PETG ou PLA, 0,12 mm, bico 0,4, 2 perímetros, detalhe mínimo 0,8 mm, com suporte, ~2 h 47 min e ~39 g (estimativa por volume, ±40%). Kit opcional (não fabricado): `display_maq` com a janela para cima (sem suporte), `eletronica_maq` e `espelho_maq` com suporte, `led_pir_maq` com a cúpula para cima. Kit ~2 h 10 min e ~33 g. Parâmetros finais: `maquete/LEIA-ME.txt`.
- **Corte a laser (opcional, não fabricado):** chapa de 1,5 mm, "o mais fino disponível" (acrílico, MDF ou papelão de ~1-1,5 mm), área útil 400 x 300 mm. Vermelho = corte, preto = gravação. Gravar primeiro, cortar depois. ~26 min no total (estimativa, 5 min de preparo por arquivo).
- **Teste (opcional):** cortar `teste_encaixe_maq` (rasgo, lingueta, furo de pino) e, se precisar, ajustar `CHAPA_MAQUETE_E` antes das chapas reais.
- **Montagem do kit (opcional):** colar display, LED/PIR, eletrônica e espelho; encaixar as chapas verticais no chapéu; vestir no topo do `totem_maq`; passar 8 pinos de arame Ø1 mm x 15 mm (furos Ø1,2 mm) e dobrar as pontas.
- **Produção em tamanho real (opcional, não fabricada):** ~24 h de impressão e ~602 g de filamento (estimativa) e ~66 min de laser; suporte na cunha solar, na moldura do espelho e sob a aba do alojamento LED/PIR. Fixação no totem: 8 barras roscadas M6x110, 16 porcas e 16 arruelas M6 e EVA de 2 mm; na produção, porca antifurto. Cobre totens de 220 a 260 mm de largura e 60 a 80 mm de profundidade.
- **Eletrônica (opcional):** ESP32, e-ink Waveshare 7,5", PIR HC-SR501, LED 1 W, controlador solar CN3791 MPPT 6 V (o TP4056 não aceita painel de 6 V) e bateria 18650. O token da API Olho Vivo fica fora do repositório.

## Crédito e remix (peça baixada, bônus +0,5)

Regra do bônus: a peça baixada precisa ter função real no projeto, creditada com link; a parte principal do redesign é do autor. Hoje nenhuma peça baixada está integrada. Candidatos (autor e licença PENDENTES: o MakerWorld bloqueou a leitura automática, HTTP 403; abrir no navegador, conferir a licença e a furação):

| Candidato | Link | Uso possível |
| --- | --- | --- |
| Solar panel pole mount, poste de 48 mm (ID 2682685) | https://makerworld.com/models/2682685 | Referência de fixação em poste |
| Meshtastic / MeshCore Solar Panel Bracket & Mount (ID 2579223) | https://makerworld.com/models/2579223 | Suporte articulado de painel |
| Meshtastic Node Solar Station (ID 1570539) | https://makerworld.com/models/1570539 | Suportes de painel de 25° |
| SenseCAP Solar Node P1 mount (ID 2812768) | https://makerworld.com/models/2812768 | Fixação em tubo ou poste com abraçadeira |

Texto de crédito (preencher e colar na descrição): "Peça `<nome>` de `<autor>`, `<link>`, licença `<licença>`, usada como `<função no módulo>`. Restante do projeto: autoria própria (Zonari)." Se a peça for base de uma peça nova, publicar como "Remix" e creditar o autor original. Copiar o mesmo crédito para a seção 8 do PDF.

## Passo a passo de publicação

1. Imprimir `maquete_completa.stl` e tirar a foto real (`campo/prototipo/`).
2. Entrar em https://makerworld.com com conta Bambu Lab.
3. Escolher "Upload"; subir `maquete_completa.stl` como impressão principal e depois, como opcionais, os demais STL da maquete e os de produção; DXF, SVG e PDF vão como anexos.
4. Colar título, descrição (PT e EN) e tags; escolher a categoria (por exemplo "Home/Outdoor").
5. Subir as fotos (capa primeiro) e escolher a licença explicitamente.
6. Se usou peça de terceiros, marcar "Remix" e colar o crédito com o link.
7. Conferir a visibilidade (pública) e publicar.
8. **Copiar o link público do modelo e colar em `campo/makerworld_link.txt`** (uma linha). Rodar `python gerar.py` em `relatorio/`; o link aparece na capa, na seção 1 e na seção 8 do PDF.

Fonte das regras: https://wiki.bambulab.com/en/makerworld/tutorials/how-to-upload-models e https://makerworld.com/community-guidelines
