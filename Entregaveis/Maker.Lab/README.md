# Maker Lab: módulo solar para ponto de ônibus de bairro

Entrega da disciplina Project-Based Maker Lab (professor Caio Rodrigues de Sousa), Global Solution FIAP 2026 (CitizenTech). Parte física do Zonari, o app de mapa de risco por hexágono H3 para quem anda a pé em São Paulo (MVP: https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net).

## O que é

O objeto é o ponto de ônibus de bairro que só tem a placa da SPTrans presa no poste: sem previsão de chegada, sem luz, sem ver quem se aproxima por trás. O redesign são duas unidades presas ao mesmo poste, sem obra, ligadas por cabo em eletroduto metálico. Unidade superior (a partir de 2,74 m; espelho no ponto mais baixo): painel solar a 23°, caixa de eletrônica e bateria, LED com sensor de presença e espelho convexo de Ø180 mm. Unidade de leitura (centro da tela a ~1,50 m): só o display e-ink de 7,5" com a previsão do próximo ônibus (API Olho Vivo da SPTrans), em caixa reforçada, para leitura confortável por baixa visão, idosos e cadeirantes. A solução é passiva (sem app, sem QR code). Decisão e alternativas descartadas: `docs/engineering/decisions/2026-11-11-maker-modulo-ponto-onibus.md`.

## Estrutura

| Pasta | Conteúdo |
| --- | --- |
| `cad/` | CAD paramétrico em Python; `parametros.py` é o único lugar das medidas |
| `fabricacao/` | `kit_minimo/` (fabricar primeiro), `folha_fabricacao.pdf`, STL (impressão 3D) e DXF/SVG (laser) gerados, mais `LEIA-ME.txt` |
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
3. Fabricar o **kit mínimo** [DECIDIDO 2026-11-11], nesta ordem (parâmetros e parafusos M3 em `fabricacao/kit_minimo/LEIA-ME.txt`; 1 página para levar ao laboratório: `fabricacao/folha_fabricacao.pdf`):
   1. Imprimir e cortar a **peça de teste de encaixe** (`fabricacao/kit_minimo/teste_encaixe.stl`, `.dxf` ou `.svg`).
   2. **Medir** o encaixe com paquímetro e **ajustar** a folga em `cad/parametros.py` se precisar (depois `python gerar.py` em `cad/`).
   3. Só então fabricar as **peças reais**: cortar e gravar `painel_frontal_tela` (MDF ou acrílico 3 mm, ~9 min) e imprimir `moldura_display` (~1 h 38 min, ~42 g, estimativas). Montar com 4x M3x10 escareado + arruela + porca.
   4. Fotografar e salvar em `campo/prototipo/`: `laser.jpg`, `impressao_3d.jpg`, `montado.jpg` e, se der, `no_poste.jpg` (nomes em `campo/LEIA-ME.md`).

   Juntas, as duas peças são o protótipo da unidade de leitura e cumprem a rubrica (1 laser + 1 impressa). O CAD completo tem 10 STL e 5 peças de laser, já contando as peças do kit e o teste de encaixe; as outras 8 STL e 3 peças de laser são opcionais (~128 h de impressão no total, estimativa).
4. Escolher e baixar 1 peça do MakerWorld (candidatos em `pesquisa/makerworld_bonus.md`), verificar autor e licença, integrá-la ao módulo e fotografar. Vale +0,5 de bônus.
5. Publicar no MakerWorld seguindo `textos/makerworld.md` (título de até 60 caracteres, descrição, fotos reais, arquivos com o kit mínimo primeiro, crédito).
6. Colar o link público em `campo/makerworld_link.txt` (uma linha) e regerar o PDF.
7. Conferir os links clicáveis do PDF e enviar no portal da disciplina até 19/11/2026, 23h55 (um envio por equipe).

Opcional: vídeo de até 2 minutos (bônus de +0,5; a nota máxima da disciplina continua 14) e display funcional com ESP32 e e-ink.

## Limites do que está pronto

- Display simulado (gravado a laser) no protótipo; a previsão real via Olho Vivo não foi implementada em firmware.
- Balanço de energia e custos são estimativas de projeto, sem medição em bancada nem cotação (`textos/energia.md`, `textos/capex.md`).
- Medidas da placa e do poste vêm de padrões do CAD até as medidas de campo.
- Altura da tela (~1,50 m) é valor de projeto (ESTIMATIVA); a faixa da NBR 9050 não foi confirmada.
- Energia: controlador CN3791 MPPT 6 V no lugar do TP4056 (que não aceita painel de 6 V); preço em R$ não encontrado (ESTIMATIVA em `textos/capex.md`).
