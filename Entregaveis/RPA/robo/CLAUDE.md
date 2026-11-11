# robo/ — robô UiPath "Triagem de relatos de moradores"

Projeto UiPath Studio 26 (Windows, VB), `Main.xaml` único. Lê `Data/Input/relatos_recebidos.xlsx`, aplica regras de triagem, registra os relatos válidos no **Portal Zonari** (`portal/index.html`, web local) pelo Edge e grava `status`/`protocolo` de volta na planilha. Dados 100% fictícios. Como abrir/rodar/printar, resiliência, seletores e plano B: `GUIA_STUDIO.md`.

## Regra dura: só atividades dadas em aula

O aluno só pode usar o que foi ensinado; qualquer outra atividade invalida o trabalho. Lista fechada: **Sequence, Assign, If / Else If (`ui:IfElseIfV2`), For Each Row, Use Excel File (Excel Process Scope + `ExcelApplicationCard`), For Each Excel Row (`ExcelForEachRowX`), Write Cell, Write Range, Message Box, Input Dialog, Use Application/Browser (`NApplicationCard`), Type Into, Click, Get Text.** Proibido, entre outros: Invoke Workflow File (por isso um único `Main.xaml`), Try Catch, Retry Scope, Throw, Log Message, Build Data Table, Add Data Row, CSV/Text File, Create Folder, Path Exists, Invoke Method/Code, Regex, lambdas/LINQ. Expressões VB simples nos Assign/If são ok (`Trim`, `ToUpper/ToLower`, `Replace`, `Contains`, `Length`, `Double.TryParse` com `InvariantCulture`, `Path.Combine`).

## Fluxo (`Main.xaml`, Sequences nomeadas com anotação)

`Inicializar` (raiz, URL do portal, contadores, `|`) > `Excel Process Scope > Use Excel File` (Save changes) > `Ler configuração` (monta `|A|B|` de `Bairros`/`Categorias`) > `Triar relatos` (For Each Excel Row em `Respostas`, sem cabeçalho, colunas por letra; If / Else If: pular se status já preenchido, texto curto, bairro, categoria, coordenada, dado pessoal, alerta, duplicado, senão `Registrar no portal`) > `Finalizar` (Click `exportar`, Message Box com o resumo).

## Mapa

- `Data/Input/relatos_recebidos.xlsx`: abas `Respostas` (A..K; J `status` e K `protocolo` escritos pelo robô), `Bairros`, `Categorias`. 38 linhas fictícias com todos os casos.
- `portal/index.html`: formulário (ids `bairro categoria data latitude longitude texto registrar`), `#protocolo` (`ZN-0001...`, zera a cada clique: vazio = falhou), `exportar` baixa `relatos_aprovados.csv` (`relato_id,bairro,latitude,longitude,categoria,data,texto,confirmacoes`, UTF-8 sem BOM, `confirmacoes=1`), `limpar`. Estado em `localStorage`.
- `referencia/`: `regras.py` (mesmas regras e ordem), `gerar_dados.py` (seed 26: **reseta** o xlsx e regrava `esperado/`), `test_regras.py`. `esperado/`: `status_esperado.csv` (por linha), `relatos_aprovados.csv`, `resumo_execucao.txt`. Esperado: 38 lidos, 18 aprovados, 17 revisão (texto curto 3, bairro 3, categoria 2, coordenada 3, dado pessoal 4, alerta 2), 3 duplicados.

## O que quebra se mexer errado

- Regras vivem em dois lugares (`Main.xaml` e `regras.py`): mudou uma, mude a outra, rode `gerar_dados.py` + `pytest referencia`.
- O robô escreve na planilha de entrada: antes de rodar de novo, `python referencia/gerar_dados.py`. Sem reset, tudo é pulado (idempotência pelo status; só `FALHA NO ENVIO` é refeita).
- Ordem dos motivos importa (primeiro que falha vence). Duplicado = mesmo bairro normalizado + texto minúsculo, só entre os que passam nas outras regras.
- Nome/telefone/CPF (colunas B, C, D) nunca são lidos nem digitados (LGPD). Heurística de dado pessoal: texto contém `cpf`, `telefone`, `whats` ou `onze nove`; alerta: `bandido matar matou assassino traficante vagabundo linchar ladrão`.
- Portal e robô se acoplam por `id` dos elementos e pelo `title` da aba (`Portal Zonari*`). Mexeu num id/título: reindicar os alvos (GUIA, seção 5).
- Caminho da planilha é literal relativo (`Data\Input\...`, relativo à pasta do projeto); a URL do portal vem de `Environment.CurrentDirectory`.
- `BOM RETIRO` (sem o antigo typo `BOM RETIRE`) está nas abas `Bairros` e em `regras.BAIRROS`.

## Verificado x não verificado

`Main.xaml` foi gerado por script (fora do repo), nunca aberto no Studio. Checado: XML, prefixos, IdRefs, variáveis, só atividades da lista, propriedades e enums contra os pacotes oficiais (metadado .NET), 100% das expressões compiladas com VB real e o fluxo traduzido do próprio XAML executado nas 38 linhas contra Excel/portal simulados (0 divergências do `regras.py`; reexecução e falha de envio testadas); portal testado no Chromium (Playwright). **Só o Studio confirma:** seletores no Edge real, atributo `Timeout` em segundos, `Excel.Sheet("x").Range(...)`, `Assign` em forma de atributo (`To=`/`Value=`), `Double.TryParse` com variável por referência, carga do XAML no designer.

## Integração com o MVP / pipeline de Dados

O CSV exportado tem o esquema de `Entregaveis/Dados/amostras/relatos_ficticios.csv`, lido por `raw.carregar_relatos` (`utf-8` sem BOM). Copie `relatos_aprovados.csv` (Downloads) para a pasta `amostras/` com esse nome (ou use `ZONARI_AMOSTRAS_DIR`) e rode `raw_relatos`. `relato_id` `ZN-NNNN` não colide com `rel-NNNN`. Quando o MVP real existir, troque `urlPortal` pela URL dele.

Pastas vizinhas: `../analise/` (assessment, BPM, business case), `../../Dados/` (consome o CSV).
