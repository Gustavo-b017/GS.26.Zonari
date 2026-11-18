# RPA (entrega de Robotic Process Automation)

Roteiro operacional simples para o aluno: `PASSO-A-PASSO.md`.

Pacote da disciplina de RPA: robô UiPath de triagem de relatos (só componentes de aula; registra no Portal Zonari web) + análise (assessment, BPM, business case) + relatório PDF + roteiro de vídeo + empacotador do `.zip`. Checklist do aluno no `README.md`.

## Mapa
- `robo/`: projeto Studio e regras. Ver `robo/CLAUDE.md` (e `robo/GUIA_STUDIO.md`).
- `analise/`: assessment, BPM, business case, diagnóstico. Ver `analise/CLAUDE.md`.
- `relatorio/`: `modelo.md` (texto) + `gerar.py` (fpdf2) -> `relatorio.pdf`. Embute `relatorio/prints/*.png` (os que faltam viram aviso vermelho "PRINT PENDENTE"), puxa tabelas de `analise/*.md` (`{{tab:arquivo:N}}`, N-ésima tabela) e o resumo de `robo/referencia/esperado/`. Prints esperados: `assessment` (resultado) + `assessment_2` (respostas), `studio_main`, `studio_navegador`, `execucao_portal`, `planilha_resultado`, `resumo_messagebox`. Seção 9 do modelo (anexo "Evidências passo a passo") embute 17 prints da execução em ordem (os obrigatórios de execução + `etapa_NN_*` + `csv_exportado` (CSV exportado, etapa 13) + `planilha_resultado` como etapa 17; recortes do Studio sem a barra de status, que mostra a conta do aluno); `gerar.py` não muda, só o `modelo.md` lista os `![](prints/...)`. O PDF abre com "Resumo do projeto e ODS" (ficha + ODS 11/9/10, exigência geral do enunciado) e traz o one-pager do business case como imagem (`relatorio/figuras/onepager.png`, renderizado do `onepager.pptx` com `soffice --headless --convert-to pdf` + PyMuPDF; refazer se o pptx mudar). Diagramas As-Is/To-Be já entram como PNG. Identificação do aluno só no topo de `gerar.py`. O texto do `modelo.md` não cita arquivos de desenvolvimento (md, scripts).
- `video/`: `roteiro.md`; `link.txt` (URL do vídeo no YouTube, já criado; lido por `gerar.py` e `empacotar.py`).
- `empacotar.py`: `dist/RPA_Zonari_RM553076.zip` (ignorado pelo git); falha sem PDF, link ou prints, salvo `--rascunho`. O zip NÃO leva `.md`, `.py` nem `.gitignore` (a professora não recebe md; o PDF é autossuficiente): leva `relatorio.pdf`, `link_video.txt`, `robo/` (Main.xaml, project.json, portal, Data, evidencias, `referencia/esperado/` só dados), `analise/` (xlsx, bpmn, png, onepager.pptx) e `prints/`. Pacote final em `Pre.Entrega/RPA/`: o conteúdo do zip extraído solto (sem o zip); checklist em `docs/entregas/RPA.md`; `--reenvio` se `Entregue/RPA` existir.

## O que quebra
- Mudou número/tabela em `analise/business_case.md` ou `resultado_calculado.md` (ordem das tabelas): conferir os índices `{{tab:...:N}}` em `modelo.md`. Os números citados em texto no `modelo.md` e no `roteiro.md` (11%, 83%, payback, 12/7/5; os percentuais vêm do assessment e do business case, não das contagens do robô) são manuais.
- Mudou o robô: atualizar a seção 5 do `modelo.md`, `esperado/` e regerar o PDF.
- `Main.xaml` rodado no Studio pelo aluno em 2026-11-16: CSV idêntico ao esperado (`robo/evidencias/relatos_aprovados.csv`). Prints do Studio, do portal e da planilha são evidência do aluno.
- Sem dado pessoal real em prints, vídeo ou PDF.
