# Maker Lab

Entrega da disciplina Project-Based Maker Lab: objeto real da cidade, CAD do original e do redesign, peças a laser + 1 impressa em 3D, antes e depois com ODS, publicação no MakerWorld, PDF único com links.

**Objeto [DECIDIDO 2026-11-12, após campo]:** totem metálico independente da SPTrans (perfil retangular oco marrom, chumbado no piso; R. Cardoso de Almeida, nº 414). CAD: 240 x 90 x 2400 mm (`TOTEM_L/P/A`, ESTIMATIVA por foto; profundidade por lata de 473 ml, confiança média-alta; largura média-baixa, medir com trena). Face frontal: folha de rotas de papel (1,35-1,85 m), ícone cadeirante (~1,97 m), ícone ônibus (~2,20 m); zona proibida a peças 1,35-2,30 m, exceto a placa de rota.

**Redesign:** tudo no totem, sem furar. Unidade de leitura = sanduíche de 2 chapas a laser 300 x 400 mm prensadas por 4 barras roscadas M6x130 pelos lados (EVA 2 mm): frente = `placa_rota` (MDF gravado, substitui a folha), trás = `chapa_traseira` com a caixa do e-ink 7,5" (centro da tela 1,50 m). Unidade superior = "chapéu" em U invertido no topo (chapa horizontal + 2 verticais, z 2,31-2,40 m; na produção, 1 chapa de alumínio dobrada): caixa ESP32/CN3791/18650, LED+PIR, espelho Ø180 mm, painel solar 23° (pilha 2,372-2,562 m). Eletroduto metálico entre as duas pela face traseira. Cinta/abraçadeira e calço foram descartados. Decisão e histórico: `docs/engineering/decisions/2026-11-11-maker-modulo-ponto-onibus.md`. Para humanos: `README.md`.

## Mapa

- `cad/`: CAD paramétrico em Python (trimesh, ezdxf, matplotlib). `parametros.py` é a ÚNICA fonte de medidas (asserts falham alto: totem fora da faixa L 220-260 x P 80-100, barra vs. seção, chapa vs. mesa do laser, zona dos ícones); `gerar.py` orquestra. `chapas.py`: sanduíche (volumes 3D + geometria 2D de placa_rota, chapa_traseira, chapeu_topo, chapas verticais), `montagem.py` monta original e redesign, `pecas_leitura/superior/solar_espelho/original.py` as peças 3D. Laser: `laser.py` (peças) + `laser_io.py` (DXF/SVG): furos = CIRCLE, cantos = LWPOLYLINE com bulge, gravação (texto, ícone, molduras) em curvas (Bézier→arcos por `laser_curvas.py`, tol. 0,05 mm; 0,1 no texto grande da placa), preenchimento par/ímpar. Kit: `kit_minimo.py`, `teste_encaixe.py`, `kit_leiame.py`, `folha.py` + `render_dxf.py` (`folha_fabricacao.pdf`), `render_kit.py`. Verificações no fim de `gerar.py` (falham o build): `verificar_encaixe.py`, `verificar_laser.py`, `verificar_arquivos.py`, `verificar_totem.py` (barras fora da seção máxima, zona frontal livre, chapéu sem colisão, chapas na mesa). Não editar `fabricacao/` nem `renders/` à mão.
- `fabricacao/`: saída do CAD. `impressao_3d/*.stl` (7: caixa_display, caixa_eletronica, suporte_solar_inclinado, alojamento_led_pir, moldura_espelho, moldura_display, teste_encaixe), `laser/*.dxf|svg` (8: painel_frontal_tela, placa_rota, teste_encaixe, chapa_traseira, tampa_eletronica, chapeu_topo, chapa_vertical_topo (2x), espelho_disco), `LEIA-ME.txt` (tempos, massas, ferragens; CAD completo ~24 h, ~602 g, ~66 min de laser). Só o kit mínimo é fabricado: `kit_minimo/` (`painel_frontal_tela`, `placa_rota`, `moldura_display.stl|3mf`, `teste_encaixe.stl|dxf|svg`, `LEIA-ME.txt`; ~1 h 38 min de impressão + ~27 min de laser) e `folha_fabricacao.pdf`. Ordem: teste de encaixe, medir, ajustar, peças reais, fotos em `campo/prototipo/`. A chapa traseira não entra no kit.
- `renders/`: PNGs do CAD (original, redesign, `redesign_traseira.png`, lado a lado, cotas, explodida, peças, `kit_minimo.png`, `kit_placa_dxf.png` e demais `kit_*`).
- `pesquisa/`: pesquisa bruta com fontes e "NÃO ENCONTRADO" explícito. Insumo dos textos, não entrega.
- `textos/`: textos finais (diagnóstico, redesign, energia, capex, antes_depois, makerworld). Cada número tem fonte ou marca ESTIMATIVA. São lidos pelo PDF.
- `campo/`: fotos de campo e do protótipo + `makerworld_link.txt`, com nomes fixos definidos em `campo/LEIA-ME.md` (campo de 2026-11-12: `ponto_longe`, `folha_rotas`, `fixacao_totem`, `escala_lata`, `adesivo_arrancado`; originais em `Poste/`, que não se mexe). Entrada do PDF.
- `relatorio/`: `gerar.py` + `modelo.md` + `prancha.py`; saída `relatorio.pdf` e `relatorio.md`. Venv próprio `.venv/` (ignorado).

## Fluxo

`cad/parametros.py` -> `cad/gerar.py` -> `fabricacao/` e `renders/` -> `relatorio/gerar.py` (+ `textos/` + `campo/`) -> `relatorio/relatorio.pdf`.

`relatorio/gerar.py`: expande diretivas do `modelo.md` (`@incluir textos/x.md` sem o título, `@codigo`, `@prancha laser|3d`, `@arquivos` tabela de pastas com `kit_minimo` primeiro, `@tabela_fab` tempos/massas lidos de `fabricacao/LEIA-ME.txt`), `{{variáveis}}` e `{{pgN}}` (página da seção N, via 2 passadas, alimenta o quadro "Mapa da rubrica"); `[texto](url)` vira link; `kit_minimo/` ou `folha_fabricacao.pdf` ausentes viram linha PENDENTE; imagem inexistente vira quadro "FOTO PENDENTE"; link do MakerWorld ausente vira "LINK PENDENTE"; sumário e links clicáveis via fpdf2. `prancha.py` desenha as pranchas lendo os DXF/STL na hora e monta as tabelas de `@arquivos`/`@tabela_fab`. Identificação (nome, RM, professor, links) no topo do `gerar.py`.

## O que quebra se mexer errado

- Renomear arquivos em `campo/` ou `renders/` sem ajustar `relatorio/modelo.md`: o PDF mostra "FOTO PENDENTE", sem erro.
- Mudar `TOTEM_L/P` fora da faixa suportada ou `BARRA_L` incompatível com `TOTEM_P_MAX`: `gerar.py` falha nos asserts (intencional).
- Mudar `parametros.py` sem rodar `cad/gerar.py`: textos e PDF descrevem medidas antigas; `LEIA-ME.txt` e as pranchas só acompanham após regerar.
- Cabeçalho `# ` do primeiro nível em `textos/*.md` é descartado na inclusão no PDF; `##` vira `###`.
- Seções do `modelo.md` seguem as etapas 01-06 e a rubrica; renumerar seção exige ajustar o mapa (`{{pgN}}`) e as referências "seção N" do texto.
- Números de `textos/` (energia, capex, tempo exposto) são estimativas; se um valor mudar num texto, conferir os outros (ex.: total do CAPEX e peso do filamento vêm do `LEIA-ME.txt`).

## Pendências (reflexo do estado atual)

Itens em `docs/engineering/pending/2026-11-11-maker-*.md`: medir o totem com trena (campo-fotos-medidas; fotos de campo feitas), fabricação do kit mínimo e fotos (`laser.jpg`, `impressao_3d.jpg`, `montado.jpg`, opcional `no_poste.jpg`), publicação no MakerWorld e peça bônus (nenhuma peça baixada integrada hoje) e display funcional com ESP32 (opcional). `TOTEM_L/P/A` são ESTIMATIVA por foto (largura prioridade). Altura da tela ~1,50 m é valor de projeto (NBR 9050 não confirmada). Energia usa CN3791, não TP4056 (painel de 6 V); um dos totens fica sob copa de árvore (sombra no painel, não medida). Preços dos itens novos (barras M6, EVA, MDF) são ESTIMATIVA, sem cotação. Display do protótipo é simulado; não há firmware. O PDF mostra pendentes só nas fotos do protótipo e no link do MakerWorld.
