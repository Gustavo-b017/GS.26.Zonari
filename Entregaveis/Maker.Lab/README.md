# Maker Lab: módulo solar para ponto de ônibus de bairro

Entrega da disciplina Project-Based Maker Lab (professor Caio Rodrigues de Sousa), Global Solution FIAP 2026 (CitizenTech). Parte física do Zonari, o app de mapa de risco por hexágono H3 para quem anda a pé em São Paulo (MVP: https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net).

## O que é

O objeto é o totem da SPTrans do ponto de ônibus de bairro (perfil metálico retangular oco, 250 x 66 x 2.400 mm medidos com trena em 2026-11-16, chumbado no piso; visto na R. Cardoso de Almeida, nº 414): só uma folha de rotas de papel que descasca, sem previsão de chegada, sem luz, sem ver quem se aproxima por trás. O redesign são duas unidades presas ao próprio totem **sem furar** (patrimônio da SPTrans): sanduíches de chapas a laser prensados por barras roscadas M6 que passam pelos lados, ligados por cabo em eletroduto metálico. Unidade de leitura: **placa de rota** durável (MDF gravado) na frente, no lugar da folha, e, atrás, o display e-ink de 7,5" com a previsão do próximo ônibus (API Olho Vivo da SPTrans), centro da tela a ~1,50 m, para leitura confortável por baixa visão, idosos e cadeirantes. Unidade superior: "chapéu" no topo do totem (a partir de ~2,37 m; espelho no ponto mais baixo) com painel solar a 23°, caixa de eletrônica e bateria, LED com sensor de presença e espelho convexo de Ø180 mm. A solução é passiva (sem app, sem QR code). Decisão e alternativas descartadas: `docs/engineering/decisions/2026-11-11-maker-modulo-ponto-onibus.md`.

## Estrutura

| Pasta | Conteúdo |
| --- | --- |
| `cad/` | CAD paramétrico em Python; `parametros.py` é o único lugar das medidas |
| `fabricacao/` | `maquete/` (maquete 1:10; só `maquete_completa.stl` é fabricada), `folha_fabricacao.pdf`, e em `impressao_3d/` e `laser/` os STL e DXF/SVG de produção em tamanho real, mais `LEIA-ME.txt` |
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

Os números que dependem de campo, exceto as medidas do totem (trena), estão marcados ESTIMATIVA.

1. Fotos de campo: feitas em 2026-11-12 (5 fotos em `campo/`, nomes em `campo/LEIA-ME.md`).
2. Medir o totem com trena: **feito em 2026-11-16** (5 fotos `campo/trena_*.png`): face larga/frontal 250 mm, face estreita 66 mm, altura 2.400 mm. O CAD aceita 220 a 260 x 60 a 80; para outro totem, trocar `TOTEM_L/P/A` em `cad/parametros.py` e rodar `python gerar.py` em `cad/`, depois em `relatorio/`.
3. Fabricar a **peça única da maquete 1:10** [DECIDIDO 2026-11-16]: imprimir `fabricacao/maquete/maquete_completa.stl` em 3D (com suporte; ~2 h 47 min, ~39 g, estimativa; parâmetros em `fabricacao/maquete/LEIA-ME.txt`; folha de 1 página: `fabricacao/folha_fabricacao.pdf`). A atividade aceita um só processo de fabricação (impressão 3D ou laser) e basta ao menos uma peça fabricada.
   Fotografar e salvar em `campo/prototipo/maquete_completa.jpg` (opcional: `no_totem.jpg`; nomes em `campo/LEIA-ME.md`).

   O totem da maquete é encurtado (trecho de 0,10 a 1,30 m removido, marcado por um friso), base de 60 x 40 x 3 mm, ~140 mm de altura. O kit de 5 STL `*_maq`, as chapas a laser da maquete, o teste de encaixe e os arquivos em tamanho real (7 STL e 8 peças de laser em `fabricacao/impressao_3d/` e `laser/`; ~24 h e ~602 g, estimativa) são arquivos de fabricação para reprodução, não fabricados.
4. Escolher e baixar 1 peça do MakerWorld (candidatos em `pesquisa/makerworld_bonus.md`), verificar autor e licença, integrá-la ao módulo e fotografar. Vale +0,5 de bônus.
5. Publicar no MakerWorld seguindo `textos/makerworld.md` (título de até 60 caracteres, descrição, fotos reais, arquivos com a maquete primeiro, crédito).
6. Colar o link público em `campo/makerworld_link.txt` (uma linha) e regerar o PDF.
7. Conferir os links clicáveis do PDF e enviar no portal da disciplina até 19/11/2026, 23h55 (envio individual).

Opcional: vídeo de até 2 minutos (bônus de +0,5; a nota máxima da disciplina continua 14) e display funcional com ESP32 e e-ink.

## Limites do que está pronto

- Display simulado (parte da peça impressa) no protótipo; a previsão real via Olho Vivo não foi implementada em firmware.
- Balanço de energia e custos são estimativas de projeto, sem medição em bancada nem cotação (`textos/energia.md`, `textos/capex.md`).
- Medidas do totem (`TOTEM_L/P/A`) medidas com trena em 2026-11-16; posições da folha e dos ícones vêm de foto. Preços de barras M6, EVA e MDF são ESTIMATIVA.
- Altura da tela (~1,50 m) é valor de projeto (ESTIMATIVA); a faixa da NBR 9050 não foi confirmada.
- Energia: controlador CN3791 MPPT 6 V no lugar do TP4056 (que não aceita painel de 6 V); preço em R$ não encontrado (ESTIMATIVA em `textos/capex.md`).

## Entrega
- Enviar: `relatorio/relatorio.pdf` com links clicáveis (MakerWorld e repositório).
- Onde: portal da disciplina (FIAP). Prazo: 19/11/2026 23h55. Mapa de status por pasta e fluxo: README raiz, seção "Gestão de entregas".
- Pacote: `python scripts/preparar_entrega.py Maker.Lab` (na raiz do repo) monta o pacote em `Pre.Entrega/Maker.Lab/` e recusa se faltar artefato. Exige `campo/makerworld_link.txt` e a foto `campo/prototipo/maquete_completa.jpg`.
- Pendências: o checklist acima (fabricação e MakerWorld).
