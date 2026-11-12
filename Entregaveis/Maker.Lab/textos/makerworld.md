# Rascunho da publicação no MakerWorld

Cole os campos abaixo na página de upload. Antes de publicar, preencha os itens marcados como pendentes.

## Título

Módulo solar para ponto de ônibus: previsão, luz e espelho no poste (Zonari)

## Descrição (PT)

Pontos de ônibus de bairro em São Paulo costumam ter só a placa presa no poste: sem previsão de chegada, sem luz e sem ver quem se aproxima por trás. A espera média na cidade é de 24 min (27 min na zona leste; Rede Nossa São Paulo, 2024).

Este módulo prende no poste existente, sem obra: painel solar inclinado a 23° (latitude de SP), display e-ink de 7,5" para a previsão do próximo ônibus (API Olho Vivo da SPTrans), LED com sensor de presença e espelho convexo de Ø180 mm. A solução é passiva: sem app, sem QR code, sem campanha.

O redesign são duas unidades no mesmo poste: a superior (a partir de 2,74 m: painel solar, eletrônica, LED+PIR e espelho) e a de leitura (e-ink com centro a ~1,50 m, em caixa reforçada, para leitura confortável por baixa visão, idosos e cadeirantes). Kit mínimo de fabricação, que forma o protótipo da unidade de leitura: `painel_frontal_tela` (corte a laser e gravação) e `moldura_display` (impressão 3D). O CAD completo (abraçadeira bipartida e calço de poste em TPU, caixa do display, cunha solar a 23°, alojamento do LED/PIR, moldura do espelho, placa redesenhada e disco do espelho) está nos arquivos como material opcional. No protótipo o display é simulado, gravado a laser; a versão funcional usa ESP32 e e-ink.

Medidas do poste e da placa: o modelo é paramétrico (Python); troque as medidas em `cad/parametros.py` e rode `gerar.py`. Código e documentação: https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Maker.Lab

Projeto da Global Solution FIAP 2026 (CitizenTech). ODS 11, 7, 16 e 5. Parte do projeto Zonari, mapa de atenção por hexágono para quem anda a pé em SP: https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net

Créditos: ver abaixo.

## Description (EN, short)

Pole-mounted module for bus stops that only have a sign: solar panel tilted 23 degrees, 7.5" e-ink display for next-bus predictions (SPTrans Olho Vivo API), PIR-activated LED and a convex mirror. No civil works, no app, no QR code. Parametric CAD (Python) generates STL for FDM printing and DXF/SVG for laser cutting. Prototype uses a laser-engraved mock display. Part of the Zonari project (FIAP Global Solution 2026).

## Tags

bus stop, ponto de ônibus, solar, e-ink, ESP32, urban, smart city, public space, laser cut, citizen tech, São Paulo, safety

## Arquivos a subir

**Kit mínimo (protótipo da unidade de leitura):** `fabricacao/laser/painel_frontal_tela` (`.dxf` e `.svg`) e `fabricacao/impressao_3d/moldura_display.stl`. Capa e fotos reais do kit.

**CAD completo (disponível, opcional)**, conforme o CAD vigente em `fabricacao/`; peças de referência:

Impressão 3D (`fabricacao/impressao_3d/`):
- `abracadeira_frente.stl`, `abracadeira_tras.stl`, `calco_poste.stl` (TPU 95A, imprimir 4x)
- `caixa_display.stl`, `caixa_eletronica.stl`, `moldura_display.stl`
- `suporte_solar_inclinado.stl`
- `alojamento_led_pir.stl`
- `moldura_espelho.stl`

Corte a laser (`fabricacao/laser/`): `painel_frontal_tela`, `tampa_eletronica`, `placa_parada_redesenhada` e `espelho_disco`, cada um em `.dxf` e `.svg`.

Guia de montagem: `fabricacao/LEIA-ME.txt` e `renders/explodida.png`. Capa e fotos: ver abaixo.

Opcional: um `.3mf` com todas as peças em um projeto do Bambu Studio (gerar a partir dos STL; o repositório hoje tem só STL).

## Fotos

- Capa: foto do protótipo montado, de `campo/prototipo/` (fotos reais, não print do slicer nem render). O MakerWorld exige foto real para licença CC0 e recomenda para todas.
- Também: peças impressas, corte a laser, montagem no poste (ou em bancada) e a comparação lado a lado do render (`renders/lado_a_lado.png`) como imagem secundária.

## Instruções de impressão e corte

- **Impressão (FDM, Bambu Lab, cubo máximo 250 mm):** PETG (ou ASA, para uso externo), camada 0,2 mm, 3-4 paredes, 20-30% de preenchimento; calço do poste em TPU 95A (4 cópias de `calco_poste.stl`, uma meia-casca cada). Peças na orientação de impressão. Suporte na cunha solar (teto inclinado), na moldura do espelho (aro e braço) e sob a aba do alojamento LED/PIR. Folga de encaixe de 0,3 mm. Tempo do kit mínimo: ~2 h 48 min só da moldura do display (estimativa por volume, ±40%); CAD completo: ~129 h (mesma estimativa; ver `fabricacao/LEIA-ME.txt`).
- **Corte a laser:** MDF ou acrílico de 3 mm, área útil 400 x 300 mm. Vermelho = corte, preto = gravação. Gravar primeiro, cortar depois. A placa redesenhada vem girada 90° para caber.
- **Parafusos:** M3x16 (4 pinos da caixa), M3x12 (caixa-abraçadeira, cunha-caixa, alojamento LED, espelho), M5x30 + porca M5 (abraçadeira, 4x). Na produção, parafuso antifurto.
- **Eletrônica (opcional):** ESP32, e-ink Waveshare 7,5", PIR HC-SR501, LED 1 W, controlador solar CN3791 MPPT 6 V (o TP4056 não aceita painel de 6 V) e 18650 (`textos/capex.md`, `textos/energia.md`). O token da API Olho Vivo fica fora do repositório (arquivo `secrets.h` ignorado no git).

## Crédito da peça baixada (bônus)

Candidatos pesquisados em `pesquisa/makerworld_bonus.md`. **Todos os autores e licenças estão como "verificar autor/licença": o MakerWorld bloqueou a leitura automática (HTTP 403).** Abrir cada link no navegador, conferir a licença (se proíbe derivados, não pode remixar) e a furação do painel escolhido.

| Candidato | Link | Uso possível no projeto | Autor / licença |
| --- | --- | --- | --- |
| Solar panel pole mount para poste de 48 mm (ID 2682685) | https://makerworld.com/models/2682685 | Referência de fixação em poste | verificar autor/licença |
| Meshtastic / MeshCore Solar Panel Bracket & Mount (ID 2579223) | https://makerworld.com/models/2579223 | Suporte articulado de painel | verificar autor/licença |
| Meshtastic Node Solar Station (ID 1570539) | https://makerworld.com/models/1570539 | Suportes de painel de 25° | verificar autor/licença |
| SenseCAP Solar Node P1 mount (ID 2812768) | https://makerworld.com/models/2812768 | Fixação em tubo/poste com abraçadeira | verificar autor/licença |

Regra do bônus (+0,5): a peça baixada precisa ter função real no projeto, creditada com link, e a parte principal do redesign é da equipe. Hoje nenhuma peça baixada está integrada no CAD; escolher uma, imprimi-la e fotografá-la integrada ao módulo. Texto sugerido de crédito (preencher): "Peça `<nome>` de `<autor>`, `<link>`, licença `<licença>`, usada como `<função>`. Restante do projeto: equipe Zonari." Se usar como base, publicar como "Remix" e creditar o autor original.

## Passo a passo de publicação

1. Entrar em https://makerworld.com com conta Bambu Lab.
2. Escolher "Upload" e subir os STL (e o `.3mf`, se gerado). Os DXF/SVG vão como arquivos anexos.
3. Colar título, descrição (PT e EN), tags e categoria (por exemplo "Home/Outdoor" ou "Hobby").
4. Subir as fotos reais (capa primeiro) e escolher a licença explicitamente.
5. Se usou peça de terceiros, marcar como "Remix", colar o crédito e o link.
6. Conferir a visibilidade e publicar.
7. Copiar o link público do modelo e salvar em `campo/makerworld_link.txt` (uma linha). Rodar `python gerar.py` em `relatorio/` para o PDF incluir o link.

Fonte das regras: https://wiki.bambulab.com/en/makerworld/tutorials/how-to-upload-models e https://makerworld.com/community-guidelines
