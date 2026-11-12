# Maker Lab

Entrega da disciplina Project-Based Maker Lab: objeto real da cidade, CAD do original e do redesign, 1 peça a laser + 1 impressa em 3D, antes e depois com ODS, publicação no MakerWorld, PDF único com links. Objeto: ponto de ônibus de bairro de SP (placa da SPTrans no poste). Redesign: módulo solar passivo preso ao poste (e-ink com previsão Olho Vivo, LED+PIR, espelho convexo Ø180 mm). Decisão: `docs/engineering/decisions/2026-11-11-maker-modulo-ponto-onibus.md`. Para humanos: `README.md` (checklist do aluno).

## Mapa

- `cad/`: CAD paramétrico em Python (trimesh, ezdxf, matplotlib). `parametros.py` é a ÚNICA fonte de medidas; `gerar.py` orquestra. Não editar `fabricacao/` nem `renders/` à mão.
- `fabricacao/`: saída do CAD. `impressao_3d/*.stl` (8 peças), `laser/*.dxf|svg` (3 peças), `LEIA-ME.txt` (tempos, materiais, parafusos).
- `renders/`: PNGs do CAD (original, redesign, lado a lado, cotas, explodida, peças).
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

Itens em `docs/engineering/pending/2026-11-11-maker-*.md`: fotos e medidas de campo, fabricação do protótipo e fotos, publicação no MakerWorld e peça bônus (nenhuma peça baixada integrada hoje), altura do display contra 2,2 m e display funcional com ESP32 (opcional). Valores de `parametros.py` marcados PADRAO são estimativas até as medidas de campo. Display do protótipo é simulado; não há firmware.
