# robo/ — robô UiPath "Triagem de relatos de moradores"

Projeto UiPath Studio 26 (Windows, VB), `Main.xaml` único. Lê `Data/Input/relatos_recebidos.xlsx`, aplica 2 regras simples, registra os relatos válidos no **Portal Zonari** (`https://zonari-portal.vercel.app`, fonte em `portal/index.html`) pelo Edge e grava `status`/`protocolo` de volta na planilha. Dados 100% fictícios. Como abrir/rodar/printar, seletores e plano B: `GUIA_STUDIO.md`. [DECIDIDO 2026-11-16] Robô enxuto de propósito: o aluno é iniciante e só viu a Main Sequence; 2 regras, 2 contadores, dados enxutos. [DECIDIDO 2026-11-16] Reinicia a cada execução (para poder testar): limpa o portal no início e regrava status/protocolo de todas as linhas; não há regra de pular.

## Regra dura: só atividades dadas em aula

Qualquer outra atividade invalida o trabalho. Lista fechada: **Sequence, Assign, If / Else If (`ui:IfElseIfV2`), For Each Row, Use Excel File (`ExcelApplicationCard`, sem Excel Process Scope), For Each Excel Row (`ExcelForEachRowX`), Write Cell, Write Range, Message Box, Input Dialog, Use Application/Browser (`NApplicationCard`), Type Into, Click, Get Text.** Proibido, entre outros: Invoke Workflow File (por isso um único `Main.xaml`), Try Catch, Retry Scope, Log Message, Build Data Table, CSV/Text File, Invoke Method/Code, Regex, lambdas/LINQ. Expressões VB simples nos Assign/If são ok (`Trim`, `ToLower`, `Contains`, `Length`).

## Fluxo (`Main.xaml`, 28 atividades)

`Main Sequence` (variáveis `strTexto strStatus strProtocolo intAprovados intRevisao`; contadores com valor padrão 0 no painel Variables, sem Assign de zerar) > `Use Browser` Edge + Click `limpar` (zera o portal: protocolo volta a `ZN-0001`, CSV só com esta execução; o handler do `limpar` não usa `confirm()`) > `Use Excel File` (Save changes) > `For Each Excel Row` em `Respostas` (`HasHeaders`, colunas pelo nome: `CurrentRow.ByField("texto").AsText`) > Assign `strTexto` > If / Else If, na ordem (a primeira que bate vence):
1. texto com menos de 15 caracteres após `Trim`: `REVISAO: texto curto`.
2. texto minúsculo contém `cpf`/`telefone`/`whats`/`onze nove`: `REVISAO: dado pessoal`.
3. senão: `Use Browser` Edge no portal, Type Into x6, Click `registrar`, Get Text `protocolo`, `APROVADO` + Write Cell `status` e `protocolo`.

Depois do loop: `Use Browser` > Click `exportar` > Message Box `Aprovados: X / Revisao: Y`. [DECIDIDO 2026-11-16] O portal é publicado estático na Vercel (projeto `zonari-portal`, `https://zonari-portal.vercel.app`) porque `file://` falhou na máquina do aluno; a URL é texto simples no `Url` dos 2 Use Browser. Republicar após mexer no `portal/index.html`: `vercel deploy --prod --yes` dentro de `portal/` (`portal/.vercel/` é ignorado pelo git; não ligar o repo à Vercel). Precisa de internet. Sem `ContinueOnError` em nenhuma atividade de UI; cartões com `InteractionMode=Simulate` (valores do enum no 25.10.32: HardwareEvents, Simulate, DebuggerApi, WindowMessages, Background). Primeira execução real abriu o portal sem página (causa provável: `DebuggerApi` + erro engolido, trocado por `Simulate`).

## Mapa

- `Data/Input/relatos_recebidos.xlsx`: 1 aba `Respostas` com cabeçalho; A `data`, B `bairro`, C `categoria`, D `latitude`, E `longitude`, F `texto`, G `status`, H `protocolo` (G/H escritos pelo robô). 12 linhas fictícias, seed 26. Sem colunas de nome/telefone/CPF.
- `portal/index.html`: formulário (ids `bairro categoria data latitude longitude texto registrar`), `#protocolo` (`ZN-0001...`), `exportar` baixa `relatos_aprovados.csv` (`relato_id,bairro,latitude,longitude,categoria,data,texto,confirmacoes`, UTF-8 sem BOM, `confirmacoes=1`), `limpar`. Estado em `localStorage`.
- `referencia/`: `regras.py` (mesmas 2 regras e ordem), `gerar_dados.py` (seed 26: **reseta** o xlsx e regrava `esperado/`), `test_regras.py` (pytest). `esperado/`: `status_esperado.csv`, `relatos_aprovados.csv`, `resumo_execucao.txt`. Esperado: 12 lidos, 7 aprovados (`ZN-0001`..`ZN-0007`), 5 em revisão (texto curto 2, dado pessoal 3).

## O que quebra se mexer errado

- Regras vivem em dois lugares (`Main.xaml` e `regras.py`): mudou uma, mude a outra, rode `gerar_dados.py` + `pytest referencia`.
- O robô escreve na planilha de entrada, mas toda linha recebe status novo a cada execução (G sobrescrito; H sobrescrito nos aprovados, e nas revisões o H já é vazio pelos dados determinísticos). Rodar 2x dá o mesmo resultado (12/7/5). `gerar_dados.py` só regera dados e `esperado/`.
- Ordem das regras importa (primeira que bate vence).
- LGPD: a planilha não tem coluna de nome/telefone/CPF; texto que cita `cpf`, `telefone`, `whats` ou `onze nove` vai para revisão e nada disso é digitado no portal.
- Portal e robô se acoplam por `id` dos elementos e pelo `title` da aba (`Portal Zonari*`). Mexeu num id/título: reindicar os alvos (GUIA, seção 5). Portal inalterado.
- Caminho da planilha é literal relativo (`Data\Input\...`, relativo à pasta do projeto).

## Verificado x não verificado

`Main.xaml` gerado por script e rodado no Studio pelo aluno em 2026-11-16: CSV exportado idêntico ao esperado (7 aprovados, ZN-0001..0007; Message Box `Aprovados: 7 / Revisao: 5`). Checado fora do Studio: XML, prefixos, variáveis, só atividades da lista, pytest verde e simulação do XAML sobre o xlsx (0 divergência do `regras.py`). **Ainda não verificado individualmente (a execução passou, mas não foi inspecionado ponto a ponto):** `Simulate` abrindo o portal online no Edge fechado; Use Excel File sem Excel Process Scope; `ExcelForEachRowX` com `HasHeaders` e `Range("A1:H500")` (plano B: a aba inteira); `ByField` com cabeçalho, inclusive no Write Cell; `Default="0"` na Variable; seletores no Edge real e `Timeout="30"`; Assign em forma de atributo; carga do XAML no designer; Click em `limpar` num cartão `Use Browser` extra no início.

## Integração com o MVP / pipeline de Dados

O CSV exportado tem o esquema de `Entregaveis/Dados/amostras/relatos_ficticios.csv`, lido por `raw.carregar_relatos` (`utf-8` sem BOM). Copie `relatos_aprovados.csv` (Downloads) para `amostras/` com esse nome (ou use `ZONARI_AMOSTRAS_DIR`) e rode `raw_relatos`. `relato_id` `ZN-NNNN` não colide com `rel-NNNN`.

Pastas vizinhas: `../analise/` (assessment, BPM, business case), `../../Dados/` (consome o CSV).
