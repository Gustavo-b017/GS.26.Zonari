# Guia: abrir e rodar o robô no UiPath Studio 26

Projeto `ZonariTriagemRelatos` (Windows, VB). Um único `Main.xaml`. Dados fictícios (CPFs inválidos, telefones `(11) 90000-00NN`).

Fluxo, igual ao das aulas: **planilha > navegador > grava de volta na planilha**. O moderador lia cada relato da planilha do formulário, conferia e digitava os válidos no Portal Zonari. O robô faz isso.

## 1. Abrir

1. Studio > **Abrir** > `project.json` desta pasta (`Entregaveis/RPA/robo/`). Aceite restaurar os pacotes: `UiPath.System.Activities 26.4.0-preview`, `UiPath.Excel.Activities 3.6.0-preview`, `UiPath.UIAutomation.Activities 25.10.32` (marque "incluir pré-lançamento" se pedir).
2. Abra `Main.xaml`. Estrutura (cada bloco é uma Sequence nomeada, com anotação explicando a etapa):
   `Inicializar` > `Excel Process Scope > Use Excel File > [Ler configuração, Triar relatos]` > `Finalizar`.

## 2. Preparar e rodar

1. **Edge** instalado, extensão do UiPath para Edge habilitada (Studio > Ferramentas > Extensões da UiPath). Se os seletores não acharem a página, em `edge://extensions` marque "Permitir acesso a URLs de arquivo" na extensão UiPath (o portal abre como `file:///`).
2. Excel instalado. `Data/Input/relatos_recebidos.xlsx` **fechado**.
3. Entrada limpa: rode `python referencia/gerar_dados.py` (reseta a planilha: o robô escreve nela mesmo).
4. Base do portal limpa: abra `portal/index.html` no Edge e clique **Limpar base** (o protocolo `ZN-0001` só repete se a base estiver vazia).
5. **Depurar arquivo > Executar** em `Main.xaml`.

## 3. O que acontece na tela

1. O Excel abre a planilha (some em segundo plano); o robô monta as listas de bairros e categorias válidos.
2. Linha por linha: aplica as regras. Revisão/duplicado: só grava o status na coluna J. Válido: o Edge abre o portal (na 1ª vez; depois reaproveita a aba), o robô digita os 6 campos, clica **Registrar**, lê o protocolo, grava o protocolo na coluna K e o status `APROVADO` na J.
3. No fim, clica **Exportar CSV** no portal (o Edge baixa `relatos_aprovados.csv` na pasta **Downloads**, no esquema do pipeline de Dados) e mostra um Message Box com o resumo.

**Esperado com a entrada limpa:** 38 lidos, **18 aprovados** (`ZN-0001` a `ZN-0018`), **17 em revisão** (texto curto 3, bairro inválido 3, categoria inválida 2, coordenada inválida 3, possível dado pessoal 4, palavra de alerta 2), **3 duplicados**, 0 falhas, 0 pulados. Conferência linha a linha: `referencia/esperado/status_esperado.csv`; CSV do portal: `referencia/esperado/relatos_aprovados.csv`; resumo: `referencia/esperado/resumo_execucao.txt`.

Rodar de novo sem resetar: todas as linhas com status são puladas (`Pulados: 38`), nada é reenviado. Só `FALHA NO ENVIO` é refeita.

## 4. Resiliência (só com o que foi dado em aula)

- **Reexecução idempotente:** o status na coluna J é a memória do robô; linha já processada é pulada. `Save after each row = Yes` no For Each Excel Row grava a planilha a cada linha, então uma parada no meio não perde o que já foi feito.
- **Validação antes de digitar:** 6 regras (If / Else If) rodam antes de abrir o navegador; o portal ainda revalida (campos obrigatórios, data, números).
- **Conferência do envio:** o portal zera o campo `protocolo` a cada clique em Registrar. Protocolo vazio no Get Text = `FALHA NO ENVIO` (o robô segue para a próxima linha).
- **Propriedades das atividades de UI:** `ContinueOnError = True` (Type Into, Click, Get Text e os cartões do navegador: um erro de elemento não derruba o robô, vira falha de envio); `Timeout = 15` s nas atividades e 30 s no cartão; **Verify**: Type Into em modo Auto (`VerifyExecutionTypeIntoOptions Mode=Appears`), Click sem verificação; cartão do navegador com `OpenMode = IfNotOpen`, `AttachMode = ByInstance`, `CloseMode = Never` (reaproveita a aba, não fecha o Edge).
- **LGPD:** nome, telefone e CPF (colunas B, C, D) nunca são lidos nem digitados.

## 5. Se o seletor não bater (reindicar o alvo)

Os alvos usam o `id` dos elementos do portal, ex.: `<webctrl id='bairro' tag='INPUT' />`, escopo `<html app='msedge.exe' title='Portal Zonari*' />`. Ids: `bairro`, `categoria`, `data`, `latitude`, `longitude`, `texto` (TEXTAREA), `registrar`, `protocolo` (SPAN), `exportar`.
Se uma atividade ficar com alvo vermelho ou der "elemento não encontrado": abra o portal no Edge, clique na atividade (Type Into / Click / Get Text), **Indicate target on screen** e clique no campo certo; confirme que o Edge está na tela. Repita por atividade (9 alvos + `exportar`). Se a janela do Studio mostrar outro título de aba, ajuste o escopo (`title='Portal Zonari*'`).

## 6. O que printar para a entrega

1. `Main.xaml` aberto com as Sequences recolhidas (visão geral) e depois "Triar relatos" expandida (mostra o If / Else If).
2. O ramo "Registrar no portal" expandido (Use Browser > Type Into x6 > Click > Get Text > Write Cell).
3. O portal no Edge com a tabela de relatos registrados e o `ZN-00NN` visível.
4. A planilha depois da execução, com as colunas `status` e `protocolo` preenchidas.
5. O Message Box do resumo e o `relatos_aprovados.csv` baixado.

## 7. Plano B: montar à mão (lista de atividades na ordem)

Se algum trecho do XAML não abrir, monte um `Main` novo só com estas atividades:

1. **Sequence** com variáveis (`raiz`, `urlPortal`, `strBairrosValidos`, `strCategoriasValidas`, `strChavesVistas` String; contadores Int32).
2. **Assign** (x9): raiz, URL do portal, listas `"|"`, contadores 0.
3. **Excel Process Scope > Use Excel File** (caminho da planilha, Save changes = Yes).
4. **For Each Excel Row** em `Excel.Sheet("Bairros").Range("A2:A500")` + **Assign** que concatena `valor & "|"`; idem para `Categorias`.
5. **For Each Excel Row** em `Excel.Sheet("Respostas").Range("A2:K500")` (sem cabeçalho; colunas por letra, ex. `CurrentRow.ByField("E").AsText`).
6. Dentro: **Assign** (status atual, bairro normalizado, categoria, lat, lon, texto, data, chave, TryParse das coordenadas) e **If / Else If** com os 7 motivos, na ordem: texto curto, bairro, categoria, coordenada, dado pessoal, alerta, duplicado (expressões em `Main.xaml`/`referencia/regras.py`). Pular (status já preenchido) é o primeiro `If`.
7. No `Else`: **Use Browser** (Edge, URL do portal) > **Type Into** x6 > **Click** `registrar` > **Get Text** `protocolo` > **If** protocolo preenchido > **Write Cell** coluna K.
8. **If / Else If** protocolo vazio: `FALHA NO ENVIO`, senão `APROVADO`. **Write Cell** coluna J com o status.
9. Fim: **Use Browser** > **Click** `exportar`; **Message Box** com o resumo.
