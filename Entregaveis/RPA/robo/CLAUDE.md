# robo/ — robô UiPath "Triagem de relatos de moradores"

Projeto UiPath Studio 26 (Windows, VB). Lê `Data/Input/relatos_recebidos.xlsx` (aba `Respostas`), tira dados pessoais (LGPD), normaliza, agrupa duplicados, separa revisão humana e grava CSVs no esquema de relatos do MVP. Dados 100% fictícios. Como abrir/rodar/printar e plano B: `GUIA_STUDIO.md`.

## Fluxo (`Main.xaml`)

`Inicializar` (Config + pastas + tabelas) > `LerRelatos` (Retry Scope + Excel moderno, mascara texto) > por linha, Try Catch com `TriarRelato` (regras, devolve motivo) + `RegistrarRelato` (aprova, soma `confirmacoes` ou manda para revisão) > `GravarSaidas` > `GerarResumo`. Try Catch global: Log Fatal + resumo com o erro. Linha com exceção (ex.: carimbo ilegível) vai para revisão como `erro de processamento` e o loop segue.

## Mapa

- `Workflows/*.xaml`: um por etapa; argumentos `in_/out_/io_` tipados. Lógica de regra só em `TriarRelato` (e a máscara em `LerRelatos`).
- `Data/Config/`: `Config.csv` (caixa de SP, tamanho mínimo, tentativas), `bairros_validos.csv`, `categorias_validas.csv`, `palavras_alerta.csv`.
- `Data/Input/relatos_recebidos.xlsx`: 38 linhas fictícias com todos os casos de borda. `Data/Output/`: saída do robô (ignorada pelo git).
- `referencia/`: `regras.py` (mesmas regras em Python), `gerar_dados.py` (seed 26: regera xlsx, Config e `esperado/`), `test_regras.py`. Esperado: 38 lidos, 20 aprovados, 3 duplicados (23 confirmações), 15 revisão.

## O que quebra se mexer errado

- Regras vivem em dois lugares (`TriarRelato.xaml` e `referencia/regras.py`): mudou uma, mude a outra e rode `gerar_dados.py` + testes.
- Os `.xaml` foram gerados por script (fora do repo), nunca abertos no Studio nesta máquina. Verificados contra os pacotes oficiais (propriedades/tipos das atividades por metadado .NET), as expressões VB compiladas com o VB real e as regras de `LerRelatos`/`TriarRelato` executadas nas 38 linhas e comparadas com `regras.py` (0 divergências). Não validado: carga do XAML no designer e `Retry Scope`/`Invoke Method` em execução. Editar à mão com cuidado (IdRefs únicos, `x:Members` batendo com os argumentos do `Invoke Workflow File`).
- Nome/telefone/CPF nunca podem sair de `LerRelatos` (a planilha tem as colunas B, C, D, que o `For Each Excel Row` não lê). A máscara roda também no texto de linhas que vão para revisão.
- Ordem dos motivos importa (primeiro que falha vence). Caminho da planilha em `LerRelatos` é literal relativo (`Data\Input\...`) porque o cartão do Excel moderno aceita assim; as demais pastas vêm de `Environment.CurrentDirectory`.
- Codificação: toda escrita usa `Invoke Method` `File.WriteAllText(..., New UTF8Encoding(False))` (UTF-8 sem BOM); `Entregaveis/Dados` (`raw.carregar_relatos`, `utf-8` sem `sig`) quebraria na coluna `relato_id` com BOM. Não troque por `Write Text File`.
- `Build Data Table`: `TableInfo` sem o `<TableName />` final (com ele o `DataTable.ReadXml` cria 1 linha vazia e desloca `rpa-0001`/contagens).
- Coordenada: Regex `-?[0-9]+(\.[0-9]+)?` + `Double.Parse` (sem `TryParse` ByRef); `regras.py` usa a mesma regex (`NUM_RE`).

## Integração com o MVP / pipeline de Dados

`relatos_aprovados.csv` tem o mesmo esquema de `Entregaveis/Dados/amostras/relatos_ficticios.csv`. O pipeline lê `config.AMOSTRAS / "relatos_ficticios.csv"` (`raw.carregar_relatos`; `ZONARI_AMOSTRAS_DIR` muda a pasta): para plugar, copie a saída do robô com esse nome para a pasta `amostras/` do Dados (ou aponte `ZONARI_AMOSTRAS_DIR` para uma pasta com o arquivo renomeado) e rode a task `raw_relatos`. `relato_id` `rpa-NNNN` não colide com os `rel-NNNN` da amostra.

Pastas vizinhas: `../analise/` (pasta irmã: assessment, BPM e business case), `../../Dados/` (consome a saída).
