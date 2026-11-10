## 1. Escolha do processo e jornada do cidadão

O Zonari mostra ao morador onde há mais registros de ocorrência por hexágono H3, combinando os BOs públicos da SSP-SP com relatos de moradores. O vocabulário do produto é "atenção", nunca "perigo". Os relatos chegam por formulário/planilha, de moradores e associações de bairro, e o app ainda não tem backend próprio para recebê-los.

**Jornada do cidadão.** O morador vê um problema (furto, iluminação, perturbação), envia o relato pelo formulário e espera vê-lo no mapa do bairro. Entre o envio e o mapa existe um gargalo: um moderador voluntário copia cada relato, procura duplicados, apaga dados pessoais (nome, CPF, telefone, inclusive escritos no texto), confere bairro, categoria e coordenada, decide publicar ou segurar e digita na planilha que alimenta o Zonari. São cerca de 80 relatos por dia a 4 minutos cada (5,3 h/dia), com erro humano e risco de LGPD quando um CPF escapa para o mapa público.

**Processo escolhido: triagem de relatos de moradores.** É repetitivo, baseado em regras, de entrada digital e estruturada, e sem API disponível. O outro candidato avaliado, o download dos BOs da SSP-SP, foi descartado como caso de RPA (seção 3). O robô `ZonariTriagemRelatos` (UiPath Studio) faz a triagem de ponta a ponta e deixa ao moderador só as exceções.

## 2. Assessment do processo

Planilha oficial de assessment (Process Assessment Tool) preenchida com o processo. As respostas gravadas na coluna E:

{{tab:assessment/resultado_calculado.md:1}}

Resultado calculado (mesmas fórmulas do Excel, conferidas em Python):

{{tab:assessment/resultado_calculado.md:2}}

![Resultado da planilha de assessment (print do Excel)](prints/assessment.png)

Leitura: baixo esforço de implementação (11%) e alto benefício (83%), com 0,67 FTE e cerca de 1.151 h/ano liberadas. Observação: o nome definido `Stability` do modelo aponta para uma célula vazia, então o Excel ignora a estabilidade; contando-a, a facilidade vai a 13%, na mesma faixa Low Effort. O modelo foi mantido intacto.

## 3. Diagnóstico: RPA ou API?

Dois processos do Zonari foram avaliados com os critérios de viabilidade da aula.

| Critério | Triagem de relatos | Download SSP-SP |
|---|---|---|
| Interface disponível | Só formulário/planilha, sem API | URL estável, acesso HTTP direto |
| Volume e repetição | 80 relatos/dia, trabalho humano de 5,3 h/dia | 1 download por ciclo do pipeline, segundos |
| Erro manual | Frequente (digitação, dado pessoal esquecido) | Nenhum |
| Regras e dado estruturado | Sim, julgamento só nas exceções | Sim, mas trivial |
| Assessment | 11% Low Effort / 83% High Benefit | Benefício praticamente nulo |
| Veredito | **RPA adequado** | **Integração HTTP, não é RPA** |

**Contraexemplo: download da SSP-SP.** O processo passa nos filtros técnicos (digital, estruturado, baseado em regras), mas falha no que importa: existe interface programática. Um robô de tela seria mais frágil, mais caro (licença e máquina) e mais lento que um `requests` em Python dentro do pipeline de Dados. Por isso o download segue em HTTP, já implantado, e não vira robô.

**RPA como solução tática.** Para a triagem, o RPA ocupa a lacuna enquanto o relato entra por planilha: prazo curto, sem backend de relatos e custo zero no piloto (UiPath Community). Quando o app tiver API e backend próprios, a validação nativa (schema, checagem de bairro/categoria/coordenada, máscara antes de gravar, deduplicação por consulta e rejeição imediata com mensagem ao morador) faz o mesmo com mais robustez, e o robô deve ser desligado. As regras do robô viram a especificação do backend futuro, então nada se perde. Pontos de atenção: acoplamento ao layout da planilha, regex que não cobre todo dado pessoal em texto livre (por isso há fila de revisão) e lista de palavras de alerta que exige manutenção.

**Decisão:** automatizar a triagem com UiPath; manter o download da SSP-SP em Python/HTTP; planejar a troca do robô por validação nativa.

## 4. Modelagem BPM (As-Is e To-Be)

Os dois fluxos estão em BPMN 2.0 (`analise/bpm/as_is.bpmn` e `to_be.bpmn`, importáveis no Bizagi ou bpmn.io). Cada diagrama ocupa uma página em paisagem.

!![BPM As-Is: o moderador faz tudo à mão](../analise/bpm/as_is.png)

!![BPM To-Be: o robô faz a triagem, o moderador só revisa exceções](../analise/bpm/to_be.png)

Principais mudanças do As-Is para o To-Be:

- Leitura, mascaramento de CPF/telefone e normalização passam do moderador para o robô, sempre pela mesma regra.
- A validação (texto, bairro, categoria, coordenada, palavra de alerta) vira uma sequência de decisões determinísticas; o que falha vai para a fila de revisão com o motivo, nunca é descartado em silêncio.
- Duplicados são agrupados em um relato com contagem de `confirmacoes`.
- A saída são dois CSVs (aprovados e revisão) e um resumo da execução, no esquema do pipeline de Dados.
- O moderador deixa de digitar e passa a decidir apenas os casos ambíguos.

## 5. O robô no UiPath Studio

Projeto `ZonariTriagemRelatos` (UiPath Studio 26, Windows, VB). Lê `Data/Input/relatos_recebidos.xlsx` (aba `Respostas`, 38 linhas 100% fictícias com todos os casos de borda) e grava CSVs em `Data/Output/`.

**Arquitetura dos workflows** (`Main.xaml` orquestra, um workflow por etapa):

| Workflow | Papel |
|---|---|
| Main | Fluxo principal, Try Catch global e loop por linha |
| Inicializar | Lê Config, cria pastas e as tabelas de aprovados, revisão e duplicados |
| LerRelatos | Retry Scope + Excel moderno; mascara o texto; nunca lê nome, telefone nem CPF |
| TriarRelato | Regras de uma linha; devolve o motivo (vazio = aprovado) |
| RegistrarRelato | Aprova, soma confirmacoes em duplicado ou envia à revisão |
| GravarSaidas | Escreve os CSVs (UTF-8 sem BOM) |
| GerarResumo | Escreve resumo_execucao.txt |

**Regras de triagem**, na ordem em que são avaliadas (o primeiro motivo que falha vence): texto vazio ou curto (menos de 15 caracteres), bairro inválido (lista de 26 bairros), categoria inválida (6 categorias), coordenada inválida, coordenada fora da caixa de São Paulo, palavra de alerta (termos agressivos, em respeito ao tom "atenção"). A chave de duplicidade é bairro + texto normalizado (sem acento, minúsculo).

**Resiliência.** (1) `Retry Scope` na leitura do Excel: 3 tentativas, para arquivo aberto ou travado. (2) `Try Catch` por linha: uma exceção (por exemplo carimbo ilegível) manda a linha para revisão como `erro de processamento` e o loop segue. (3) `Try Catch` global: Log Fatal, e o resumo é gravado com o erro. (4) Logs por etapa e por relato (Info; Warn para revisão; Error para linha com exceção) no painel Output. Os parâmetros ficam em `Data/Config/` (caixa de SP, tamanho mínimo, tentativas, bairros, categorias, palavras de alerta), sem valor fixo no fluxo.

**LGPD.** Nome, telefone e CPF ficam em colunas que o robô não lê. CPF e telefone escritos dentro do texto livre são mascarados (`***.***.***-**` e `(**) *****-****`), inclusive nas linhas enviadas à revisão. Todos os dados de teste são fictícios (CPFs inválidos, telefones `(11) 90000-00NN`).

![Main.xaml no UiPath Studio](prints/studio_main.png)

![Sub-workflow (TriarRelato) no UiPath Studio](prints/studio_subworkflow.png)

![Execução: logs no painel Output](prints/execucao_output.png)

![Saídas geradas em Data/Output](prints/saidas.png)

**Resultado esperado da execução** (`referencia/esperado/resumo_execucao.txt`, gerado pelas mesmas regras em Python com semente fixa, para comparar com a saída do Studio):

```
{{resumo}}
```

Em resumo: 38 relatos lidos, 20 aprovados (únicos), 3 duplicados agrupados (23 confirmações) e 15 enviados à revisão.

## 6. Integração com o MVP e o pipeline de Dados

`relatos_aprovados.csv` tem o esquema `relato_id,bairro,latitude,longitude,categoria,data,texto,confirmacoes`, idêntico ao de `Entregaveis/Dados/amostras/relatos_ficticios.csv`. O pipeline de Dados lê esse arquivo em `raw.carregar_relatos` (pasta definida por `ZONARI_AMOSTRAS_DIR`), cruza os relatos com os hexágonos H3 na camada gold e alimenta o export de atenção usado pelo MVP e pela IA Generativa.

Para plugar: copiar a saída do robô para a pasta `amostras/` do pipeline com o nome `relatos_ficticios.csv` (ou apontar `ZONARI_AMOSTRAS_DIR` para uma pasta com o arquivo renomeado) e rodar a task `raw_relatos`. Os ids `rpa-NNNN` não colidem com os `rel-NNNN` da amostra. A fila `relatos_revisao.csv` não entra no pipeline: é a lista de trabalho do moderador. Assim o robô é o primeiro elo da cadeia relato do morador, triagem e anonimização, hexágono H3 e mapa de atenção.

## 7. Business case

Premissas de mercado e do piloto (sem medição real, o app ainda não tem tráfego):

| Premissa | Valor |
|---|---|
| Volume e tempo manual | 80 relatos/dia, 4 min cada, 260 dias úteis |
| Valor-hora do moderador | R$ 29,75 (salário R$ 2.800 + 70% de encargos, 160 h) |
| Automação do trabalho | 83% (benefício do assessment) |
| Licença comercial (cenário B) | R$ 1.400/mês e investimento de R$ 12.000 (porte Pequeno do material de aula) |
| Desenvolvimento e manutenção (cenário A) | 80 h (R$ 4.800) e 4 h/mês, a R$ 60/h |

Custo anual As-Is x To-Be, com o cenário A (UiPath Community, piloto) e o B (licença comercial):

{{tab:business_case/business_case.md:2}}

ROI e payback:

{{tab:business_case/business_case.md:3}}

Ponto de virada: com R$ 1,65 de valor por relato automatizado, o volume mínimo para o robô se pagar é:

{{tab:business_case/business_case.md:4}}

Leitura: o piloto no cenário A se paga em menos de 2 meses. O cenário B é o conservador: payback de cerca de 10 meses e folga pequena sobre o ponto de virada (payback em 12 meses exige cerca de 74 relatos/dia). Ressalva honesta: o moderador hoje é voluntário, então o custo As-Is é custo de oportunidade; o ganho real é capacidade e prazo de publicação. Ganhos não financeiros: LGPD padronizada e auditável, menor tempo entre relato e publicação, critérios iguais para todos e moderador focado nos casos que pedem julgamento.

Riscos principais: baixo volume (usar Community, revisar no ponto de virada), mudança de layout da planilha (validação de colunas e Try Catch global), dado pessoal que escapa da regex (revisão humana e testes com amostras sintéticas), palavras de alerta mal calibradas (lista versionada, dúvida vai à revisão) e robô virar dívida quando o app tiver backend (tratar como solução tática).

## 8. Limitações e próximos passos

- Os `.xaml` foram gerados por script e validados por parse XML e referências; a execução no Studio é comprovada pelos prints desta entrega.
- Volume, AHT e taxas de exceção e erro são estimativas do piloto; medir com `resumo_execucao.txt` e recalcular o business case.
- A regex de CPF/telefone não cobre todo dado pessoal em texto livre, e a lista de palavras de alerta exige manutenção.
- O robô depende do layout da planilha e do Excel instalado (atividades modernas de Excel).
- Próximos passos: agendar a execução diária no Orchestrator, ligar a saída direto ao pipeline de Dados e substituir o robô por validação nativa quando o backend de relatos existir.

## Vídeo da solução

{{link_video}}
