# Maker Lab: módulo solar para ponto de ônibus de bairro

Entrega da disciplina Project-Based Maker Lab (professor Caio Rodrigues de Sousa), Global Solution FIAP 2026 (CitizenTech). Parte física do Zonari, o app de mapa de risco por hexágono H3 para quem anda a pé em São Paulo (MVP: https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net).

## O que é

O objeto é o ponto de ônibus de bairro que só tem a placa da SPTrans presa no poste: sem previsão de chegada, sem luz, sem ver quem se aproxima por trás. O redesign é um módulo preso ao poste existente, sem obra: painel solar inclinado a 23°, display e-ink de 7,5" com a previsão do próximo ônibus (API Olho Vivo da SPTrans), LED com sensor de presença e espelho convexo de Ø180 mm. A solução é passiva (sem app, sem QR code). Decisão e alternativas descartadas: `docs/engineering/decisions/2026-11-11-maker-modulo-ponto-onibus.md`.

## Estrutura

| Pasta | Conteúdo |
| --- | --- |
| `cad/` | CAD paramétrico em Python; `parametros.py` é o único lugar das medidas |
| `fabricacao/` | STL (impressão 3D) e DXF/SVG (laser) gerados, mais `LEIA-ME.txt` |
| `renders/` | PNGs do original, redesign, lado a lado, cotas e vista explodida |
| `pesquisa/` | Pesquisa bruta com fontes (dimensões, diagnóstico, Olho Vivo, CAPEX, MakerWorld) |
| `textos/` | Textos do trabalho: diagnóstico, redesign, energia, CAPEX, antes e depois, MakerWorld |
| `campo/` | Onde soltar as fotos de campo e do protótipo e o link do MakerWorld |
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

Os números dos textos que dependem de campo estão marcados como pendentes.

1. Ir ao ponto de dia e tirar as 3 fotos de campo (nomes em `campo/LEIA-ME.md`).
2. Medir: placa (largura, altura, espessura), circunferência do poste e altura da base da placa. Trocar `PLACA_L`, `PLACA_A`, `PLACA_E`, `POSTE_CIRC` e `ALTURA_INSTALACAO` em `cad/parametros.py` e rodar `python gerar.py` em `cad/`. As linhas marcadas PADRAO são estimativas.
3. Fabricar: cortar a laser os 3 arquivos de `fabricacao/laser/` (MDF ou acrílico 3 mm) e imprimir as 8 peças de `fabricacao/impressao_3d/` (o calço do poste em TPU, 2 unidades; cerca de 62 h no total, estimativa). Fotografar as peças e o módulo montado (nomes em `campo/LEIA-ME.md`).
4. Escolher e baixar 1 peça do MakerWorld (candidatos em `pesquisa/makerworld_bonus.md`), verificar autor e licença, integrá-la ao módulo e fotografar. Vale +0,5 de bônus.
5. Publicar no MakerWorld seguindo `textos/makerworld.md` (título, descrição, fotos reais, arquivos, crédito).
6. Colar o link público em `campo/makerworld_link.txt` e regerar o PDF.
7. Conferir os links clicáveis do PDF e enviar no portal da disciplina até 19/11/2026, 23h55 (um envio por equipe).

Opcional: vídeo de até 2 minutos (bônus de +0,5; a nota máxima da disciplina continua 14) e display funcional com ESP32 e e-ink.

## Limites do que está pronto

- Display simulado (gravado a laser) no protótipo; a previsão real via Olho Vivo não foi implementada em firmware.
- Balanço de energia e custos são estimativas de projeto, sem medição em bancada nem cotação (`textos/energia.md`, `textos/capex.md`).
- Medidas da placa e do poste vêm de padrões do CAD até as medidas de campo.
