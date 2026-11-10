# RPA (entrega de Robotic Process Automation)

Pacote da disciplina de RPA: robô UiPath de triagem de relatos + análise (assessment, BPM, business case) + relatório PDF + roteiro de vídeo + empacotador do `.zip`. Checklist do aluno no `README.md`.

## Mapa
- `robo/`: projeto Studio e regras. Ver `robo/CLAUDE.md` (e `robo/GUIA_STUDIO.md`).
- `analise/`: assessment, BPM, business case, diagnóstico. Ver `analise/CLAUDE.md`.
- `relatorio/`: `modelo.md` (texto) + `gerar.py` (fpdf2) -> `relatorio.pdf`. Embute `relatorio/prints/*.png` (os que faltam viram aviso vermelho "PRINT PENDENTE"), puxa tabelas de `analise/*.md` (`{{tab:arquivo:N}}`, N-ésima tabela) e o resumo de `robo/referencia/esperado/`. Identificação do aluno só no topo de `gerar.py`.
- `video/`: `roteiro.md`; `link.txt` é criado pelo aluno (lido por `gerar.py` e `empacotar.py`).
- `empacotar.py`: `dist/RPA_Zonari_RM553076.zip` (ignorado pelo git); falha sem PDF, link ou prints, salvo `--rascunho`.

## O que quebra
- Mudou número/tabela em `analise/business_case.md` ou `resultado_calculado.md` (ordem das tabelas): conferir os índices `{{tab:...:N}}` em `modelo.md`. Os números citados em texto no `modelo.md` e no `roteiro.md` (11%, 83%, 38/20/3/15, payback) são manuais.
- Mudou o robô: atualizar a seção 5 do `modelo.md`, `esperado/` e regerar o PDF.
- Os `.xaml` nunca foram executados nesta máquina: os prints do Studio são evidência do aluno.
- Sem dado pessoal real em prints, vídeo ou PDF.
