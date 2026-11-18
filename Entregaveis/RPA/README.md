# RPA: triagem de relatos de moradores (UiPath)

Entrega de Robotic Process Automation da Global Solution FIAP 2026 (CitizenTech, turma 4ESPR, profa. Cibele Lopes Ribeiro). O robô `ZonariTriagemRelatos` lê relatos de moradores em planilha Excel, aplica 2 regras simples (If / Else If), registra os válidos no Portal Zonari (página web pública em `https://zonari-portal.vercel.app`, tela de moderação do MVP) pelo Edge e grava status e protocolo de volta na planilha; o portal exporta `relatos_aprovados.csv` no esquema do pipeline de Dados. Só componentes dados em aula; texto com CPF/telefone vai para revisão e não é digitado no portal (LGPD). Dados 100% fictícios.

## Estrutura

| Pasta/arquivo | O que é |
|---|---|
| `robo/` | Projeto UiPath Studio (`project.json`, `Main.xaml` único, `Data/Input/`, `portal/index.html`), guia e referência em Python |
| `analise/` | Assessment (xlsx), BPM As-Is/To-Be (bpmn + png), business case (md + pptx), diagnóstico RPA x API |
| `relatorio/` | `modelo.md` + `gerar.py` geram `relatorio.pdf`; prints do aluno em `relatorio/prints/` |
| `video/` | `roteiro.md` (até 3 min) e checklist de gravação; o aluno cria `link.txt` |
| `empacotar.py` | Gera `dist/RPA_Zonari_RM553076.zip` (ignorado pelo git) |

## Checklist do aluno (em ordem)

Todos os comandos rodam dentro de `Entregaveis/RPA` (`cd` até a pasta). Dependências do PDF: `pip install -r relatorio/requirements.txt`.

0. Antes de rodar: xlsx fechado no Excel (o robô reinicia sozinho a cada execução: limpa o portal e regrava status e protocolo), internet ligada e extensão UiPath do Edge instalada.
1. Abrir `robo/project.json` no UiPath Studio e rodar `Main.xaml` (roteiro em `PASSO-A-PASSO.md`; detalhe técnico em `robo/GUIA_STUDIO.md`).
2. Conferir o resultado com `robo/referencia/esperado/` (12 lidos, 7 aprovados ZN-0001..0007, 5 em revisão). Opcional: salvar o CSV exportado em `robo/evidencias/relatos_aprovados.csv` (entra no zip).
3. Tirar os prints e salvar em `relatorio/prints/`: `studio_main.png`, `studio_navegador.png` (card Use Browser com Type Into/Click/Get Text), `execucao_portal.png` (portal com relatos e protocolos), `planilha_resultado.png` (colunas G e H preenchidas), `resumo_messagebox.png`, e o `assessment.png` (passo 4). A pasta `relatorio/prints/` já existe (vazia). Print do portal (`execucao_portal.png`) em viewport mobile (F12 do Edge, alternar dispositivo, 390 px de largura); os demais são de desktop. Nome exato, minúsculas e `.png`. Os prints da execução (`etapa_NN_*` + os obrigatórios) já estão em `relatorio/prints/` e entram no anexo (seção 9) do PDF; nos do Studio, cortar a barra de status inferior (mostra a conta).
4. Abrir `analise/assessment/process_assessment_zonari.xlsx` no Excel, conferir com `resultado_calculado.md` e salvar o print do resultado em `relatorio/prints/assessment.png`.
5. Conferir os `.bpmn` no Bizagi ou bpmn.io e abrir o `onepager.pptx`.
6. Gravar o vídeo seguindo `video/roteiro.md`, subir e criar `video/link.txt` (só a URL).
7. `python relatorio/gerar.py` e conferir `relatorio/relatorio.pdf`: sem aviso vermelho "PRINT PENDENTE" nem "PENDENTE" de vídeo. Rodar de novo sempre que um print ou o link mudar.
8. `python empacotar.py` (falha dizendo o que falta; `--rascunho` ignora as faltas).
9. Enviar `dist/RPA_Zonari_RM553076.zip` pela atividade do Teams (canal diferente das demais disciplinas), até 19/11/2026 às 23h55.

Pontuação: documentação 3, vídeo 3, automação 8.

## Entrega
- Enviar: `RPA_Zonari_RM553076.zip` (PDF autossuficiente + `robo/` com `.xaml` + `analise/` + prints + `link_video.txt`, sem nenhum `.md`), gerado por `python empacotar.py` aqui dentro.
- Onde: abertura da atividade no **Teams** (não é o portal das outras disciplinas). Prazo: 19/11/2026 23h55. Mapa de status por pasta e fluxo: README raiz, seção "Gestão de entregas".
- Pacote: `python scripts/preparar_entrega.py RPA` (na raiz do repo) monta o pacote em `Pre.Entrega/RPA/` (conteúdo do zip solto, sem o zip; checklist em `docs/entregas/RPA.md`) e recusa se faltar artefato. Ele usa o `empacotar.py` e extrai o zip. Com `Entregue/RPA` existente, use `--reenvio`.
- Pendências: enviar o zip no Teams até 19/11 às 23h55.
