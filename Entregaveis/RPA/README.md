# RPA: triagem de relatos de moradores (UiPath)

Entrega de Robotic Process Automation da Global Solution FIAP 2026 (CitizenTech, turma 4ESPR, profa. Cibele Lopes Ribeiro). O robô `ZonariTriagemRelatos` lê relatos de moradores em planilha, mascara dados pessoais (LGPD), valida, agrupa duplicados e grava CSVs no esquema do pipeline de Dados do Zonari. Dados 100% fictícios.

## Estrutura

| Pasta/arquivo | O que é |
|---|---|
| `robo/` | Projeto UiPath Studio (`project.json`, `Main.xaml`, `Workflows/`, `Data/`), guia e referência em Python |
| `analise/` | Assessment (xlsx), BPM As-Is/To-Be (bpmn + png), business case (md + pptx), diagnóstico RPA x API |
| `relatorio/` | `modelo.md` + `gerar.py` geram `relatorio.pdf`; prints do aluno em `relatorio/prints/` |
| `video/` | `roteiro.md` (até 3 min) e checklist de gravação; o aluno cria `link.txt` |
| `empacotar.py` | Gera `dist/RPA_Zonari_RM553076.zip` (ignorado pelo git) |

## Checklist do aluno (em ordem)

1. Abrir `robo/project.json` no UiPath Studio e rodar `Main.xaml` (passo a passo em `robo/GUIA_STUDIO.md`).
2. Comparar `robo/Data/Output/` com `robo/referencia/esperado/` (38 lidos, 20 aprovados, 3 duplicados, 15 revisão).
3. Tirar os prints e salvar em `relatorio/prints/`: `studio_main.png`, `studio_subworkflow.png`, `execucao_output.png`, `saidas.png`.
4. Abrir `analise/assessment/process_assessment_zonari.xlsx` no Excel, conferir com `resultado_calculado.md` e salvar o print do resultado em `relatorio/prints/assessment.png`.
5. Conferir os `.bpmn` no Bizagi ou bpmn.io e abrir o `onepager.pptx`.
6. Gravar o vídeo seguindo `video/roteiro.md`, subir e criar `video/link.txt` (só a URL).
7. `python relatorio/gerar.py` (dependências em `relatorio/requirements.txt`) e conferir o PDF: sem aviso vermelho de pendência.
8. `python empacotar.py` (falha dizendo o que falta; `--rascunho` ignora as faltas).
9. Enviar `dist/RPA_Zonari_RM553076.zip` pela atividade do Teams (canal diferente das demais disciplinas), até 19/11/2026 às 23h55.

Pontuação: documentação 3, vídeo 3, automação 8.
