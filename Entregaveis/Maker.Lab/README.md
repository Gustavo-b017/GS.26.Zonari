# Maker Lab: módulo solar para ponto de ônibus de bairro

Entrega da disciplina Project-Based Maker Lab (professor Caio Rodrigues de Sousa), Global Solution FIAP 2026 (CitizenTech). Parte física do Zonari, o app de mapa de risco por hexágono H3 para quem anda a pé em São Paulo (MVP: https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net).

## O que é

O objeto é o totem da SPTrans do ponto de ônibus de bairro (perfil metálico retangular oco, ~240 x 90 x 2.400 mm, chumbado no piso; visto na R. Cardoso de Almeida, nº 414, em 2026-11-12): só uma folha de rotas de papel que descasca, sem previsão de chegada, sem luz, sem ver quem se aproxima por trás. O redesign são duas unidades presas ao próprio totem **sem furar** (patrimônio da SPTrans): sanduíches de chapas a laser prensados por barras roscadas M6 que passam pelos lados, ligados por cabo em eletroduto metálico. Unidade de leitura: **placa de rota** durável (MDF gravado) na frente, no lugar da folha, e, atrás, o display e-ink de 7,5" com a previsão do próximo ônibus (API Olho Vivo da SPTrans), centro da tela a ~1,50 m, para leitura confortável por baixa visão, idosos e cadeirantes. Unidade superior: "chapéu" no topo do totem (a partir de ~2,37 m; espelho no ponto mais baixo) com painel solar a 23°, caixa de eletrônica e bateria, LED com sensor de presença e espelho convexo de Ø180 mm. A solução é passiva (sem app, sem QR code). Decisão e alternativas descartadas: `docs/engineering/decisions/2026-11-11-maker-modulo-ponto-onibus.md`.

## Estrutura

| Pasta | Conteúdo |
| --- | --- |
| `cad/` | CAD paramétrico em Python; `parametros.py` é o único lugar das medidas |
| `fabricacao/` | `maquete/` (maquete 1:10, a única fabricada), `folha_fabricacao.pdf`, e em `impressao_3d/` e `laser/` os STL e DXF/SVG de produção em tamanho real, mais `LEIA-ME.txt` |
| `renders/` | PNGs do original, redesign, lado a lado, cotas, vista explodida e da maquete |
| `pesquisa/` | Pesquisa bruta com fontes (dimensões, diagnóstico, Olho Vivo, CAPEX, MakerWorld) |
| `textos/` | Textos do trabalho: diagnóstico, redesign, energia, CAPEX, antes e depois, MakerWorld |
| `campo/` | Fotos de campo (feitas em 2026-11-12), fotos do protótipo e o link do MakerWorld; `Poste/` guarda as fotos brutas |
| `relatorio/` | Gerador do PDF único de entrega |

## Como regerar

Dentro de `Entregaveis/Maker.Lab`, uma vez (Python 3.13):

```
cd cad && python -m venv .venv && .venv/Scripts/pip install -r requirements.txt   # CAD
cd ../relatorio && python -m venv .venv && .venv/Scripts/pip install -r requirements.txt   # PDF
```

- CAD (regera `fabricacao/` e `renders/`): `cd cad && python gerar.py`
- PDF (gera `relatorio/relatorio.pdf` e `relatorio.md`): `cd relatorio && python gerar.py`

O PDF lê os PNGs de `renders/`, os arquivos de `fabricacao/`, os textos de `textos/` e as fotos de `campo/` na hora de gerar. Rode o CAD antes do PDF se mudar medidas. Identificação (nome, RM, links) no topo de `relatorio/gerar.py`.

## Checklist do aluno: o que falta

Os números que dependem de campo estão marcados ESTIMATIVA.

1. Fotos de campo: feitas em 2026-11-12 (5 fotos em `campo/`, nomes em `campo/LEIA-ME.md`).
2. Medir o totem com trena: **largura primeiro** (estimada em 240 mm por foto, confiança média-baixa; o CAD aceita 220 a 260), depois profundidade (90 mm, medida por foto com lata de 473 ml; aceita 80 a 100) e altura (2.400 mm; o dono disse "no máximo 2,5 m"). Trocar `TOTEM_L`, `TOTEM_P` e `TOTEM_A` em `cad/parametros.py` e rodar `python gerar.py` em `cad/`, depois `python gerar.py` em `relatorio/`. Se a medida cair fora da faixa, o CAD avisa.
3. Fabricar a **maquete 1:10** [DECIDIDO 2026-11-12], nesta ordem (parâmetros em `fabricacao/maquete/LEIA-ME.txt`; 1 página para levar ao laboratório: `fabricacao/folha_fabricacao.pdf`):
   1. Cortar o **teste de encaixe** (`fabricacao/maquete/teste_encaixe_maq.dxf` ou `.svg`): a lingueta entra no rasgo sem forçar e o arame de Ø1 mm passa no furo. Se precisar, ajustar `CHAPA_MAQUETE_E` em `cad/parametros.py` e rodar `python gerar.py` em `cad/`.
   2. Imprimir o **kit** (5 STL: `totem_maq`, `display_maq`, `eletronica_maq`, `led_pir_maq`, `espelho_maq`; ~2 h 36 min, ~40 g) e cortar as **chapas de 1,5 mm** (acrílico, MDF ou papelão; `placa_rota_maq` gravada, `chapa_traseira_maq`, `chapeu_topo_maq`, `chapa_vertical_topo_maq` 2x; ~26 min de laser). Estimativas.
   3. Montar: colar display, LED/PIR, eletrônica e espelho; encaixar as chapas verticais no chapéu, vestir no topo do totem e passar os 8 pinos de arame (Ø1 mm x 15 mm), dobrando as pontas.
   4. Imprimir também o **monobloco** `maquete_completa.stl` (com suporte; ~3 h 15 min, ~46 g).
   5. Fotografar e salvar em `campo/prototipo/`: `laser.jpg`, `impressao_3d.jpg`, `montado.jpg`, `maquete_completa.jpg` e, se der, `no_totem.jpg` (nomes em `campo/LEIA-ME.md`).

   A maquete é o protótipo: o totem é encurtado (trecho de 0,10 a 1,30 m removido, marcado por um friso), base de 60 x 40 x 3 mm, ~138 mm de altura. A peça a laser e a peça 3D da rubrica são as da maquete. Os arquivos em tamanho real (7 STL e 8 peças de laser em `fabricacao/impressao_3d/` e `laser/`; ~24 h e ~602 g, estimativa) são de produção e não são fabricados agora.
4. Escolher e baixar 1 peça do MakerWorld (candidatos em `pesquisa/makerworld_bonus.md`), verificar autor e licença, integrá-la ao módulo e fotografar. Vale +0,5 de bônus.
5. Publicar no MakerWorld seguindo `textos/makerworld.md` (título de até 60 caracteres, descrição, fotos reais, arquivos com a maquete primeiro, crédito).
6. Colar o link público em `campo/makerworld_link.txt` (uma linha) e regerar o PDF.
7. Conferir os links clicáveis do PDF e enviar no portal da disciplina até 19/11/2026, 23h55 (envio individual).

Opcional: vídeo de até 2 minutos (bônus de +0,5; a nota máxima da disciplina continua 14) e display funcional com ESP32 e e-ink.

## Limites do que está pronto

- Display simulado (gravado a laser) no protótipo; a previsão real via Olho Vivo não foi implementada em firmware.
- Balanço de energia e custos são estimativas de projeto, sem medição em bancada nem cotação (`textos/energia.md`, `textos/capex.md`).
- Medidas do totem (`TOTEM_L/P/A`) vêm de foto (profundidade com lata de escala); largura e altura precisam de trena. Preços de barras M6, EVA e MDF são ESTIMATIVA.
- Altura da tela (~1,50 m) é valor de projeto (ESTIMATIVA); a faixa da NBR 9050 não foi confirmada.
- Energia: controlador CN3791 MPPT 6 V no lugar do TP4056 (que não aceita painel de 6 V); preço em R$ não encontrado (ESTIMATIVA em `textos/capex.md`).

## Entrega
- Enviar: `relatorio/relatorio.pdf` com links clicáveis (MakerWorld e repositório).
- Onde: portal da disciplina (FIAP). Prazo: 19/11/2026 23h55. Mapa de status por pasta e fluxo: README raiz, seção "Gestão de entregas".
- Pacote: `python scripts/preparar_entrega.py Maker.Lab` (na raiz do repo) monta o pacote em `Pre.Entrega/Maker.Lab/` e recusa se faltar artefato. Exige `campo/makerworld_link.txt` e a foto `campo/prototipo/maquete_completa.jpg`.
- Pendências: o checklist acima (fabricação e MakerWorld).
