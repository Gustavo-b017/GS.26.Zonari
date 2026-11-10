# Guia: abrir e rodar o robô no UiPath Studio 26

Projeto `ZonariTriagemRelatos` (Windows, VB). Todos os dados são fictícios (CPFs inválidos, telefones `(11) 90000-00NN`).

## 1. Abrir

1. Studio > **Abrir** > selecione `project.json` desta pasta (`Entregaveis/RPA/robo/`).
2. Se o Studio pedir para restaurar pacotes, aceite (ou **Gerenciar Pacotes** e confira): `UiPath.System.Activities 26.4.0-preview`, `UiPath.Excel.Activities 3.6.0-preview`, `UiPath.UIAutomation.Activities 25.10.32` (marque "incluir pré-lançamento" se necessário).
3. Abra `Main.xaml`. Se algum sub-workflow der erro de validação, veja a seção 5.

## 2. Rodar

- Excel instalado é necessário (atividades modernas de Excel). Feche `Data/Input/relatos_recebidos.xlsx` se estiver aberto (o robô tenta 3 vezes, mas aberto até o fim = erro fatal registrado no resumo).
- **Depurar arquivo > Executar** em `Main.xaml`.
- O robô usa `Environment.CurrentDirectory` como raiz (no Studio é a pasta do projeto). Se as saídas não aparecerem em `Data/Output/`, troque a atribuição "Pasta raiz do projeto" em `Main.xaml` por um caminho fixo.

## 3. Onde ver o resultado

- Painel **Saída (Output)**: logs `[Inicializar]`, `[LerRelatos]`, `[TriarRelato]`, `[RegistrarRelato]` (Warn = revisão, Error = linha com erro), `[GravarSaidas]`, `[GerarResumo]`.
- `Data/Output/relatos_aprovados.csv`: esquema do MVP `relato_id,bairro,latitude,longitude,categoria,data,texto,confirmacoes`.
- `Data/Output/relatos_revisao.csv`: mesmas colunas + `motivo`.
- `Data/Output/resumo_execucao.txt`: lidos, aprovados, duplicados agrupados, revisão por motivo, erros, duração.
- Conferência: compare com `referencia/esperado/` (mesmas regras em Python). Só as linhas `Inicio` e `Duracao` do resumo diferem. Esperado: **38 lidos, 20 aprovados, 3 duplicados agrupados (23 confirmações), 15 em revisão** (texto vazio/curto 3, bairro inválido 3, categoria inválida 2, coordenada fora de SP 2, coordenada inválida 1, palavra de alerta 2, erro de processamento 2).
- Os CSVs/TXT são gravados por `InvokeMethod` `File.WriteAllText(..., New UTF8Encoding(False))`: UTF-8 sem BOM (o pipeline de Dados lê `utf-8` sem `sig`).

## 4. O que printar para a entrega

1. `Main.xaml` aberto no designer, Try Catch global e loop expandidos (mostra a orquestração).
2. `Workflows/TriarRelato.xaml` (regras: normalização, Ifs de motivo) e, se couber, `LerRelatos.xaml` (Retry Scope + Excel + máscara LGPD).
3. Painel **Saída** com os logs da execução completa.
4. Pasta `Data/Output/` no Explorer com os 3 arquivos, e `relatos_aprovados.csv` aberto.
5. `.xaml` entregues: `Main.xaml` e `Workflows/*.xaml` (ou o projeto inteiro em zip).

## 5. Plano B: se algum .xaml não abrir

Causa mais provável: propriedade de uma atividade que muda entre versões do pacote. Tente primeiro abrir os outros arquivos (cada sub-workflow é independente). Depois recrie só o que falhou, atividade por atividade. Variáveis e argumentos têm os mesmos nomes do XAML (ver `x:Members` no arquivo ou o painel Argumentos de um workflow que abriu).

**Atividades mais sensíveis a versão:** `Retry Scope` (LerRelatos), `Build Data Table` (Inicializar, LerRelatos), `Path Exists`/`Create Folder`. Substituições:

- Retry Scope: use `While` com `TryCatch` e contador (3 tentativas, `Delay` 2 s).
- Build Data Table: `Assign out_dtX = New DataTable()` e depois `Assign colAux = out_dtX.Columns.Add("coluna")` por coluna (colunas em `Inicializar.xaml`/`LerRelatos.xaml`; `colAux` tipo `DataColumn`).
- Path Exists/Create Folder: `Assign blnExiste = System.IO.Directory.Exists(caminho)` e `System.IO.Directory.CreateDirectory(caminho)` via Invoke Code.
- Escrita de arquivo já usa `Invoke Method` (`System.IO.File.WriteAllText` com `UTF8Encoding(False)`); no passo à mão, faça igual (não use `Write Text File`: pode gravar BOM).

**Fluxo mínimo à mão (Main com tudo em sequência, ~20 atividades):**

1. Variáveis: `strRaiz`, `dicConfig`, `lstBairros`, `lstCategorias`, `lstAlerta` (`List<String>`), `dtEntrada`, `dtAprovados`, `dtRevisao` (`DataTable`), `dicIndice` (`Dictionary<String,Int32>`).
2. `Assign` `strRaiz = Environment.CurrentDirectory`; `Log Message` "início".
3. `Assign` das 4 listas: `File.ReadAllLines(Path.Combine(strRaiz,"Data","Config","<arquivo>.csv"), Encoding.UTF8).Skip(1)...` (expressões completas em `Inicializar.xaml`).
4. `Build Data Table` para `dtAprovados` (relato_id, bairro, latitude, longitude, categoria, data, texto, confirmacoes, chave) e `dtRevisao` (mesmas, com `motivo` no lugar de `chave`).
5. `Retry Scope` > `Use Excel File` (`Data\Input\relatos_recebidos.xlsx`) > `For Each Excel Row` (intervalo `A2:I5000`, sem cabeçalho; colunas A, E, F, G, H, I).
6. Dentro: 3 `Assign` na variável de texto (espaços, regex CPF, regex telefone) e `Add Data Row` em `dtEntrada`.
7. `For Each Row` em `dtEntrada` > `Try Catch`.
8. Try: `Assign` das saídas normalizadas (bairro, categoria, data, chave) e `If` encadeados que preenchem `strMotivo` (texto curto, bairro, categoria, coordenada, caixa de SP, palavra de alerta).
9. `If strMotivo = ""`: se `dicIndice.ContainsKey(chave)` soma 1 em `confirmacoes`; senão `Add Data Row` em `dtAprovados` e `Assign dicIndice(chave)`. Senão `Add Data Row` em `dtRevisao`.
10. Catch: `Log Message` Error e `Add Data Row` em `dtRevisao` com motivo `erro de processamento`.
11. Fora do loop: `For Each Row` em cada tabela montando o texto CSV (`Assign`), `Invoke Method` `File.WriteAllText` x2 (CSVs) e do resumo, `Log Message` fim.

Regras exatas (iguais ao Python em `referencia/regras.py`):

| Etapa | Regra |
|---|---|
| Texto | colapsa espaços; CPF `\d{3}\.?\d{3}\.?\d{3}-?\d{2}` vira `***.***.***-**`; telefone `\(?\d{2}\)?\s?9?\d{4}-?\d{4}` vira `(**) *****-****` (CPF primeiro) |
| Bairro | trim, sem acento, maiúsculo; precisa estar em `bairros_validos.csv` |
| Categoria | trim, minúscula; precisa estar em `categorias_validas.csv` |
| Data | carimbo `yyyy-MM-dd HH:mm:ss` vira `yyyy-MM-dd`; falha = `erro de processamento` |
| Coordenada | só `-?[0-9]+(\.[0-9]+)?` (após trocar `,` por `.`); valida por Regex e converte com `Double.Parse` invariante (`TryParse` com ByRef não funciona em expressão do Studio) |
| Ordem dos motivos | texto < 15 chars, bairro, categoria, coordenada inválida, fora da caixa de SP (lat -24.01..-23.35, lon -46.83..-46.36), palavra de alerta |
| Duplicado | mesma chave `BAIRRO|texto normalizado` entre aprovados: 1 relato, `confirmacoes` = ocorrências |
| IDs | aprovados `rpa-0001...`; revisão `rev-0001...` |
