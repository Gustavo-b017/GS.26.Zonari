# Guia: abrir e rodar o robô no UiPath Studio 26

Projeto `ZonariTriagemRelatos` (Windows, VB). Um único `Main.xaml`. Dados fictícios.

Fluxo, igual ao das aulas: **planilha > navegador > grava de volta na planilha**. O moderador lia cada relato da planilha do formulário, conferia e digitava os válidos no Portal Zonari. O robô faz isso.

## 1. Abrir

1. Studio > **Abrir** > `project.json` desta pasta (`Entregaveis/RPA/robo/`). Aceite restaurar os pacotes: `UiPath.System.Activities 26.4.0-preview`, `UiPath.Excel.Activities 3.6.0-preview`, `UiPath.UIAutomation.Activities 25.10.32` (marque "incluir pré-lançamento" se pedir).
2. Abra `Main.xaml`. Estrutura: `Main Sequence > Use Excel File > For Each Excel Row (Respostas) > If / Else If`, e depois do loop `Use Browser (exportar) > Message Box`.

## 2. Preparar e rodar

1. **Edge** instalado e **fechado por completo** antes de rodar (o robô abre o portal sozinho; Edge já aberto sem a extensão deixa o robô sem enxergar a página), extensão do UiPath para Edge habilitada (Studio > Ferramentas > Extensões da UiPath). Se os seletores não acharem a página, em `edge://extensions` marque "Permitir acesso a URLs de arquivo" na extensão UiPath (o portal abre como `file:///`).
2. Excel instalado. `Data/Input/relatos_recebidos.xlsx` **fechado**.
3. Entrada limpa: rode `python referencia/gerar_dados.py` (reseta a planilha: o robô escreve nela mesmo).
4. Base do portal limpa: abra `portal/index.html` no Edge e clique **Limpar base** (o protocolo `ZN-0001` só repete se a base estiver vazia).
5. **Depurar arquivo > Executar** em `Main.xaml`.

## 3. O que acontece na tela

1. O Excel abre a planilha e o robô lê a aba `Respostas` linha por linha (a linha 1 é o cabeçalho).
2. Para cada linha, três regras, nesta ordem: já tem status (pula); texto com menos de 15 caracteres (`REVISAO: texto curto`); texto com `cpf`, `telefone`, `whats` ou `onze nove` (`REVISAO: dado pessoal`). Revisão: só grava o status na coluna G. Se nenhuma regra bate: o Edge abre o portal (na 1ª vez; depois reaproveita a aba), o robô digita os 6 campos, clica **Registrar**, lê o protocolo, grava `APROVADO` (G) e o protocolo (H).
3. No fim, clica **Exportar CSV** no portal (o Edge baixa `relatos_aprovados.csv` em **Downloads**, no esquema do pipeline de Dados) e mostra um Message Box `Aprovados: 7 / Revisao: 5`.

**Esperado com a entrada limpa:** 12 lidos, **7 aprovados** (`ZN-0001` a `ZN-0007`), **5 em revisão** (texto curto 2, dado pessoal 3). Conferência linha a linha: `referencia/esperado/status_esperado.csv`; CSV do portal: `referencia/esperado/relatos_aprovados.csv`; resumo: `referencia/esperado/resumo_execucao.txt`.

Rodar de novo sem resetar: todas as linhas já têm status e são puladas, nada é reenviado (Message Box `Aprovados: 0 / Revisao: 0`).

## 4. Detalhes que valem saber

- **Contadores:** `intAprovados` e `intRevisao` têm valor padrão 0 no painel Variables (por isso não há Assign de zerar).
- **Status é a memória do robô:** linha com status é pulada. `Save after each row` no For Each Excel Row grava a planilha a cada linha.
- **Validação antes de digitar:** as 3 regras rodam antes de abrir o navegador; o portal ainda revalida (campos obrigatórios, data, números).
- **Atividades de UI:** sem `ContinueOnError` (erro tem que aparecer), `Timeout = 15` s nas atividades e 30 s no cartão; cartão do navegador com `InteractionMode = Simulate` (o `DebuggerApi` falha ao anexar no Edge já aberto), URL `New Uri(Path.GetFullPath("portal\index.html")).AbsoluteUri` (relativa à pasta do projeto), `OpenMode = IfNotOpen`, `AttachMode = ByInstance`, `CloseMode = Never` (reaproveita a aba, não fecha o Edge).
- **LGPD:** a planilha não tem coluna de nome, telefone ou CPF; relato cujo texto cita dado pessoal vai para revisão e nunca é digitado no portal.

## 5. Se o seletor não bater (reindicar o alvo)

Os alvos usam o `id` dos elementos do portal, ex.: `<webctrl id='bairro' tag='INPUT' />`, escopo `<html app='msedge.exe' title='Portal Zonari*' />`. Ids: `bairro`, `categoria`, `data`, `latitude`, `longitude`, `texto` (TEXTAREA), `registrar`, `protocolo` (SPAN), `exportar`.
Se uma atividade ficar com alvo vermelho ou der "elemento não encontrado": abra o portal no Edge, clique na atividade (Type Into / Click / Get Text), **Indicate target on screen** e clique no campo certo; confirme que o Edge está na tela. Repita por atividade (9 alvos: 6 Type Into, `registrar`, `protocolo`, `exportar`). Se a aba tiver outro título, ajuste o escopo (`title='Portal Zonari*'`).

## 6. O que printar para a entrega

1. `Main.xaml` aberto com a visão geral (For Each Excel Row e If / Else If recolhidos) e depois o If / Else If expandido.
2. O ramo que registra no portal expandido (Use Browser > Type Into x6 > Click > Get Text > Write Cell).
3. O portal no Edge com a tabela de relatos registrados e o `ZN-00NN` visível.
4. A planilha depois da execução, com `status` e `protocolo` preenchidos.
5. O Message Box do resumo e o `relatos_aprovados.csv` baixado.

## 7. Plano B: montar à mão (lista de atividades na ordem)

Se algum trecho do XAML não abrir, monte um `Main` novo só com estas atividades:

1. **Sequence** (Main Sequence) com variáveis `strTexto`, `strStatus`, `strProtocolo` (String) e `intAprovados`, `intRevisao` (Int32, valor padrão 0).
2. **Use Excel File** (`Data\Input\relatos_recebidos.xlsx`, Save changes = Yes).
3. **For Each Excel Row** na aba `Respostas`, com cabeçalho (se o intervalo `A1:H500` der erro, use a aba inteira); colunas por nome, ex. `CurrentRow.ByField("texto").AsText`.
4. Dentro: **Assign** `strTexto` e `strStatus`, e **If / Else If** com: (1) status preenchido: não faz nada; (2) `strTexto.Length < 15`: Assign `strStatus` = `REVISAO: texto curto`; (3) texto em minúsculo contém `cpf`, `telefone`, `whats` ou `onze nove`: `REVISAO: dado pessoal`. Em (2) e (3): **Assign** `intRevisao + 1` e **Write Cell** na coluna `status`.
5. No `Else`: **Use Browser** (Edge, URL do portal) > **Type Into** x6 > **Click** `registrar` > **Get Text** `protocolo` > Assign `strStatus` = `APROVADO` > **Assign** `intAprovados + 1` > **Write Cell** `status` e **Write Cell** `protocolo`.
6. Depois do loop: **Use Browser** > **Click** `exportar`; **Message Box** com `"Aprovados: " & intAprovados & " / Revisao: " & intRevisao`.
