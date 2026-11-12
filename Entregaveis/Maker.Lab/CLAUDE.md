# Maker Lab

Entrega da disciplina Project-Based Maker Lab: objeto real da cidade, CAD do original e do redesign, 1 peça a laser + 1 impressa em 3D, antes e depois com ODS, publicação no MakerWorld, PDF único com links. Objeto: ponto de ônibus de bairro de SP (placa da SPTrans no poste). Redesign [DECIDIDO 2026-11-11]: duas unidades no mesmo poste. Superior (>= 2,74 m; espelho no ponto mais baixo): painel solar 23°, caixa de eletrônica/bateria (ESP32, controlador CN3791 MPPT, 18650), LED+PIR, espelho convexo Ø180 mm. Leitura (centro da tela ~1,50 m): só o e-ink 7,5" com previsão Olho Vivo em caixa reforçada (policarbonato 6 mm na produção). Cabo em eletroduto metálico entre as duas. Decisão: `docs/engineering/decisions/2026-11-11-maker-modulo-ponto-onibus.md`. Para humanos: `README.md` (checklist do aluno).

## Mapa

- `cad/`: CAD paramétrico em Python (trimesh, ezdxf, matplotlib). `parametros.py` é a ÚNICA fonte de medidas; `gerar.py` orquestra. Laser leve: `laser.py` (peças) + `laser_io.py` (DXF/SVG): furos e discos = CIRCLE/`<circle>`, cantos = LWPOLYLINE com bulge, gravação (texto, ícone, molduras) em curvas: SVG com Bézier nativa (M/L/Q/C), DXF com LWPOLYLINE+bulge (Bézier→arcos por `laser_curvas.py`, tol. 0,05 mm; 0,1 no texto grande da placa), preenchimento par/ímpar sem sobreposição. Não editar `fabricacao/` nem `renders/` à mão.
- `fabricacao/`: saída do CAD. `impressao_3d/*.stl`, `laser/*.dxf|svg`, `LEIA-ME.txt` (tempos, materiais, parafusos). Só o kit mínimo é fabricado (`laser/painel_frontal_tela` + `impressao_3d/moldura_display`); o restante do CAD é opcional.
- `renders/`: PNGs do CAD (original, redesign, lado a lado, cotas, explodida, peças, `kit_minimo.png`; o PDF lê o kit como imagem opcional).
- `pesquisa/`: pesquisa bruta com fontes e "NÃO ENCONTRADO" explícito. Insumo dos textos, não entrega.
- `textos/`: textos finais (diagnóstico, redesign, energia, capex, antes_depois, makerworld). Cada número tem fonte ou marca ESTIMATIVA. São lidos pelo PDF.
- `campo/`: fotos de campo e do protótipo + `makerworld_link.txt`, com nomes fixos definidos em `campo/LEIA-ME.md`. Entrada do PDF.
- `relatorio/`: `gerar.py` + `modelo.md` + `prancha.py`; saída `relatorio.pdf` e `relatorio.md`. Venv próprio `.venv/` (ignorado).

## Fluxo

`cad/parametros.py` -> `cad/gerar.py` -> `fabricacao/` e `renders/` -> `relatorio/gerar.py` (+ `textos/` + `campo/`) -> `relatorio/relatorio.pdf`.

`relatorio/gerar.py`: expande diretivas do `modelo.md` (`@incluir textos/x.md` sem o título, `@codigo`, `@prancha laser|3d`, `@arquivos`) e `{{variáveis}}`; imagem inexistente vira quadro "FOTO PENDENTE"; link do MakerWorld ausente vira "LINK PENDENTE"; sumário e links clicáveis via fpdf2. `prancha.py` desenha as pranchas lendo os DXF/STL na hora. Identificação (nome, RM, professor, links) no topo do `gerar.py`.

## O que quebra se mexer errado

- Renomear arquivos em `campo/` ou `renders/` sem ajustar `relatorio/modelo.md`: o PDF mostra "FOTO PENDENTE", sem erro.
- Mudar `parametros.py` sem rodar `cad/gerar.py`: textos e PDF descrevem medidas antigas; `LEIA-ME.txt` e as pranchas só acompanham após regerar.
- Cabeçalho `# ` do primeiro nível em `textos/*.md` é descartado na inclusão no PDF; `##` vira `###`.
- Números de `textos/` (energia, capex, tempo exposto) são estimativas; se um valor mudar num texto, conferir os outros (ex.: total do CAPEX e peso do filamento vêm do `LEIA-ME.txt`).

## Pendências (reflexo do estado atual)

Itens em `docs/engineering/pending/2026-11-11-maker-*.md`: fotos e medidas de campo, fabricação do kit mínimo e fotos (`laser.jpg`, `impressao_3d.jpg`, `montado.jpg`, opcional `no_poste.jpg`), publicação no MakerWorld e peça bônus (nenhuma peça baixada integrada hoje) e display funcional com ESP32 (opcional). A pendência de altura do display foi resolvida pelas duas unidades (decisão acima) e o arquivo removido. Altura da tela ~1,50 m é valor de projeto (NBR 9050 não confirmada). Energia usa CN3791, não TP4056 (painel de 6 V). Valores de `parametros.py` marcados PADRAO são estimativas até as medidas de campo. Display do protótipo é simulado; não há firmware.
