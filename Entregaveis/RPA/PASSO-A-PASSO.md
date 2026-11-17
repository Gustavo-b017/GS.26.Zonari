# RPA: passo a passo (Gustavo)

Prazo: **19/11/2026 23h55**, envio pelo **Teams** (atividade de RPA, canal diferente das outras disciplinas). Tudo roda em `Entregaveis/RPA`.

## O que vai no UiPath x o que NAO vai

- **UiPath Studio: só 1 coisa.** Abrir `robo/project.json` (ele carrega o `Main.xaml`) e clicar Executar.
- **Fora do UiPath:** PDF, assessment (Excel), BPM (`.bpmn/.png`), business case (`.pptx`), vídeo, zip. Isso é documentação; só entra no zip pelos scripts.
- O robô lê uma planilha Excel, digita no **Portal Zonari** (`robo/portal/index.html`, página local aberta no Edge) e grava `status`/`protocolo` de volta na planilha. Não precisa de login, conta, internet nem do MVP real.

## Mapa da pasta

| Item | É o quê | Mexe? |
|---|---|---|
| `robo/project.json` | **Abrir este no Studio** | só abrir |
| `robo/Main.xaml` | O robô (único workflow) | não |
| `robo/Data/Input/relatos_recebidos.xlsx` | Planilha de entrada (12 relatos fictícios); o robô escreve nela | resetar antes de rodar |
| `robo/portal/index.html` | Portal Zonari local (abre no Edge) | não |
| `robo/referencia/gerar_dados.py` | Reseta a planilha | rodar |
| `robo/referencia/esperado/` | Resultado esperado (para conferir) | não |
| `robo/GUIA_STUDIO.md` | Guia técnico detalhado | consulta |
| `analise/` | Assessment, BPM, business case | só conferir/abrir |
| `relatorio/prints/` | Pasta dos 6 prints (hoje vazia) | **sim: salvar prints** |
| `relatorio/gerar.py` | Gera `relatorio.pdf` | rodar |
| `video/roteiro.md` | Roteiro do vídeo | ler |
| `video/link.txt` | URL do vídeo (você cria) | **sim** |
| `empacotar.py` | Gera o zip em `dist/` | rodar |

## Passo 0: preparar

- [ ] Instalar **UiPath Studio** (Community) e **Excel** (o robô abre o xlsx de verdade) e **Microsoft Edge**.
- [ ] Studio > Ferramentas > Extensões da UiPath > instalar a extensão do **Edge**. Em `edge://extensions`, na extensão UiPath, ligar **Permitir acesso a URLs de arquivo** (o portal abre como `file:///`). Sem isso o robô não acha os campos.
- [ ] Python: `pip install -r relatorio/requirements.txt` (para o PDF).
- [ ] Resetar a planilha (o robô escreve nela; sem reset ele pula tudo): `python robo/referencia/gerar_dados.py`.
- [ ] Abrir `robo/portal/index.html` no Edge e clicar **Limpar base** (para o protocolo recomeçar em `ZN-0001`). Pode deixar a aba aberta.
- [ ] Fechar `relatos_recebidos.xlsx` no Excel e **fechar o Edge por completo** (o robô abre o portal sozinho).

## Passo 1: abrir e rodar no Studio

- [ ] Studio > **Abrir** > `Entregaveis/RPA/robo/project.json`.
- [ ] Se pedir, **restaurar dependências** (marcar "incluir pré-lançamento"): `UiPath.System.Activities 26.4.0-preview`, `UiPath.Excel.Activities 3.6.0-preview`, `UiPath.UIAutomation.Activities 25.10.32`.
- [ ] Abrir `Main.xaml`. Conferir que não há atividade com erro (vermelho) e que os alvos do navegador não estão vermelhos.
- [ ] **PRINT** `studio_main`: visão geral com Sequences recolhidas.
- [ ] Expandir o If / Else If > "Registrar no portal" até aparecer Use Browser com Type Into, Click, Get Text. **PRINT** `studio_navegador`.
- [ ] **Depurar arquivo > Executar** (Debug File > Run).
- [ ] O que acontece: Excel abre a planilha; para cada linha o robô aplica 3 regras (já tem status, texto curto, dado pessoal). Em revisão só ganha status na coluna G. Válido: Edge abre o portal, digita 6 campos, clica Registrar, lê o protocolo (coluna H) e grava `APROVADO` (G). No fim clica **Exportar CSV** (baixa `relatos_aprovados.csv` em Downloads) e abre um Message Box `Aprovados: 7 / Revisao: 5`.
- [ ] Esperado: **12 lidos, 7 aprovados (ZN-0001..0007), 5 em revisão (texto curto 2, dado pessoal 3).** Conferir com `robo/referencia/esperado/`.
- [ ] Opcional: copiar o CSV baixado para `robo/evidencias/relatos_aprovados.csv` (entra no zip).

## Passo 2: prints (salvar em `relatorio/prints/`, minúsculo, `.png`)

| Arquivo | O que aparece | Quando |
|---|---|---|
| `assessment.png` | Resultado do `analise/assessment/process_assessment_zonari.xlsx` aberto no Excel (conferir com `resultado_calculado.md`) | Antes, sem Studio |
| `studio_main.png` | `Main.xaml` aberto, Sequences recolhidas | Passo 1, antes de rodar |
| `studio_navegador.png` | Card Use Browser com Type Into, Click, Get Text | Passo 1, antes de rodar |
| `execucao_portal.png` | Portal com a tabela de relatos e protocolos `ZN-00NN`. **Viewport mobile** (Edge F12, alternar dispositivo, 390 px) | Fim da execução |
| `planilha_resultado.png` | Planilha com colunas G (status) e H (protocolo) preenchidas | Fim da execução (abrir o xlsx) |
| `resumo_messagebox.png` | Message Box `Aprovados: 7 / Revisao: 5` | Quando aparecer (não clique OK antes) |

Prints do Studio e do Excel são desktop. Sem dado pessoal real (os dados já são fictícios).

## Passo 3: vídeo (até 3 min)

- [ ] Seguir `video/roteiro.md` (tempos, fala e checklist de gravação). Sem rosto; Studio rodando ao vivo.
- [ ] Publicar com **link público** (YouTube não listado, Drive ou OneDrive aberto); testar em janela anônima.
- [ ] Criar `video/link.txt` com **só a URL** (1 linha começando com `http`).

## Passo 4: gerar PDF e zip

- [ ] `cd Entregaveis/RPA` e `python relatorio/gerar.py`. Abrir `relatorio/relatorio.pdf`: **sem** aviso vermelho "PRINT PENDENTE" nem "PENDENTE" de vídeo. Rodar de novo se mudar print ou link.
- [ ] `python empacotar.py` (em `Entregaveis/RPA`): exige PDF, `video/link.txt` e os 6 prints; senão lista o que falta. Saída: `Entregaveis/RPA/dist/RPA_Zonari_RM553076.zip` (PDF, `robo/` com `.xaml`, `analise/`, `prints/`, `link_video.txt`).
- [ ] (Opcional, raiz do repo) `python scripts/preparar_entrega.py RPA`: roda o `empacotar.py`, recusa se faltar algo e copia o zip + `ENTREGA.md` para `Pre.Entrega/RPA/`.
- [ ] Abrir o zip e conferir o conteúdo.

## Passo 5: enviar no Teams

- [ ] Abrir a atividade de **RPA no Teams** (não é o portal FIAP das outras), anexar `RPA_Zonari_RM553076.zip` e enviar antes de **19/11 23h55**. Um envio só.

## Se der erro

- **Elemento/seletor não encontrado (alvo vermelho):** abrir o portal no Edge, clicar na atividade (Type Into/Click/Get Text) > **Indicate target on screen** > clicar no campo certo. Repetir nas 9 atividades (6 Type Into, Click registrar, Get Text protocolo, Click exportar). Ids: `bairro categoria data latitude longitude texto registrar protocolo exportar`. Título da aba deve ser `Portal Zonari*`.
- **Use Browser dá erro / portal não abre:** agora o erro aparece (sem ContinueOnError). Fechar o Edge todo, conferir a extensão UiPath com acesso a URLs de arquivo e rodar de novo. Conferir que está rodando a pasta `robo/` certa (a planilha e o portal são relativos a ela).
- **Robô não enxerga o Edge:** extensão UiPath do Edge instalada e com acesso a URLs de arquivo (Passo 0); reiniciar o Edge.
- **Dependência faltando/versão:** Gerenciar pacotes > incluir pré-lançamento e instalar as 3 versões do Passo 1. Se o Studio for mais antigo que o 26 e recusar, aceitar o upgrade do projeto ou instalar o Studio mais novo.
- **Message Box `Aprovados: 0 / Revisao: 0` / nada acontece:** todas as linhas já tinham status (rodada anterior gravou na planilha daquela pasta; o robô pula linha com status). Rodar `python robo/referencia/gerar_dados.py`.
- **Protocolo não começa em ZN-0001:** clicar **Limpar base** no portal e rodar de novo.
- **Excel travado/"arquivo em uso":** fechar o xlsx no Excel e matar `EXCEL.EXE` no Gerenciador de Tarefas.
- **Não consegue fazer o Main.xaml abrir:** plano B em `robo/GUIA_STUDIO.md` seção 7 (montar à mão).
