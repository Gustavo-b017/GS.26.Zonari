## 1. Escolha do processo e jornada do cidadão

O Zonari mostra ao morador onde há mais registros de ocorrência por hexágono H3, combinando os BOs públicos da SSP-SP com relatos de moradores. O vocabulário do produto é "atenção", nunca "perigo". Os relatos chegam por formulário/planilha, de moradores e associações de bairro, e o app ainda não tem backend próprio para recebê-los.

**Jornada do cidadão.** O morador vê um problema (furto, iluminação, perturbação), envia o relato pelo formulário e espera vê-lo no mapa do bairro. Entre o envio e o mapa existe um gargalo: um moderador voluntário copia cada relato, procura duplicados, apaga dados pessoais (nome, CPF, telefone, inclusive escritos no texto), confere bairro, categoria e coordenada, decide publicar ou segurar e digita o relato no Portal Zonari (a tela de moderação do MVP), que alimenta o mapa. São cerca de 80 relatos por dia a 4 minutos cada (5,3 h/dia), com erro humano e risco de LGPD quando um CPF escapa para o mapa público.

**Processo escolhido: triagem de relatos de moradores.** É repetitivo, baseado em regras, de entrada digital e estruturada, e sem API disponível. O outro candidato avaliado, o download dos BOs da SSP-SP, foi descartado como caso de RPA (seção 3). O robô `ZonariTriagemRelatos` (UiPath Studio) lê a planilha, registra os relatos válidos no Portal Zonari pelo navegador e grava o resultado de volta na planilha, deixando ao moderador só as exceções.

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
| Interface disponível | Planilha e portal web, só pela tela, sem API | URL estável, acesso HTTP direto |
| Volume e repetição | 80 relatos/dia, trabalho humano de 5,3 h/dia | 1 download por ciclo do pipeline, segundos |
| Erro manual | Frequente (digitação, dado pessoal esquecido) | Nenhum |
| Regras e dado estruturado | Sim, julgamento só nas exceções | Sim, mas trivial |
| Assessment | 11% Low Effort / 83% High Benefit | Benefício praticamente nulo |
| Veredito | **RPA adequado** | **Integração HTTP, não é RPA** |

**Contraexemplo: download da SSP-SP.** O processo passa nos filtros técnicos (digital, estruturado, baseado em regras), mas falha no que importa: existe interface programática. Um robô de tela seria mais frágil, mais caro (licença e máquina) e mais lento que um `requests` em Python dentro do pipeline de Dados. Por isso o download segue em HTTP, já implantado, e não vira robô.

**RPA como solução tática.** O Portal Zonari é do próprio projeto: o robô digita numa tela que o próprio autor controla, sinal claro de que RPA é a ponte e não o destino. Enquanto o MVP não tem backend de relatos, o RPA ocupa a lacuna: prazo curto, sem API e custo zero no piloto (UiPath Community). Quando o portal ganhar API e validação no backend (schema, checagem de bairro/categoria/coordenada, dado pessoal, deduplicação por consulta e rejeição imediata com mensagem ao morador), isso substitui o robô, que deve ser desligado. As regras do robô viram a especificação do backend, então nada se perde. Pontos de atenção: acoplamento ao layout da planilha e aos `id` do portal, heurística de dado pessoal que não cobre todo texto livre (por isso há revisão humana) e lista de palavras de alerta que exige manutenção.

**Decisão:** automatizar a triagem com UiPath; manter o download da SSP-SP em Python/HTTP; planejar a troca do robô por validação nativa.

## 4. Modelagem BPM (As-Is e To-Be)

Os dois fluxos estão em BPMN 2.0 (`analise/bpm/as_is.bpmn` e `to_be.bpmn`, para abrir no Bizagi ou bpmn.io). Cada diagrama ocupa uma página em paisagem.

!![BPM As-Is: o moderador faz tudo à mão](../analise/bpm/as_is.png)

!![BPM To-Be: o robô faz a triagem, o moderador só revisa exceções](../analise/bpm/to_be.png)

Principais mudanças do As-Is para o To-Be:

- Leitura da planilha, normalização do bairro e validação passam do moderador para o robô, sempre pela mesma regra.
- A validação (texto, bairro, categoria, coordenada, dado pessoal, palavra de alerta, duplicado) vira uma cadeia de decisões determinísticas; o que falha recebe o status `REVISAO` com o motivo (ou `DUPLICADO`) e nunca é descartado em silêncio.
- O robô registra os relatos válidos no Portal Zonari, lê o protocolo `ZN-NNNN` devolvido e grava status e protocolo na planilha; no fim exporta `relatos_aprovados.csv` no esquema do pipeline de Dados.
- Nome, CPF e telefone nunca saem da planilha: o robô só digita bairro, categoria, data, latitude, longitude e texto.
- O moderador deixa de digitar os relatos válidos e passa a decidir apenas os marcados `REVISAO` ou `DUPLICADO`.

## 5. O robô no UiPath Studio

Projeto `ZonariTriagemRelatos` (UiPath Studio 26, Windows, VB), um único `Main.xaml`. Lê `Data/Input/relatos_recebidos.xlsx` (abas `Respostas`, `Bairros` e `Categorias`; 38 relatos 100% fictícios com todos os casos de borda), registra os válidos no **Portal Zonari** (`robo/portal/index.html`, página web local que faz o papel da tela de moderação do MVP) pelo Edge e grava `status` (coluna J) e `protocolo` (coluna K) de volta na planilha.

**Atividades usadas, e por quê só elas.** O trabalho só pode usar os componentes ensinados em aula, então o robô foi desenhado com esta lista fechada: Sequence, Assign, If / Else If, Use Excel File (Excel Process Scope), For Each Excel Row, Write Cell, Use Browser (Edge), Type Into, Click, Get Text e Message Box. Não há sub-workflows (Invoke Workflow), Try Catch, Retry Scope, Log Message, arquivos CSV nem Regex; expressões VB simples (`Trim`, `ToLower`, `Replace`, `Contains`, `Length`, `Double.TryParse`) fazem o resto.

**Estrutura do `Main.xaml`** (árvore do fluxo):

```
Sequence (Main)
 +- Assign: raiz, URL do portal, listas e contadores
 +- Excel Process Scope
     +- Use Excel File (relatos_recebidos.xlsx)
         +- For Each Excel Row (Bairros, Categorias): listas "|A|B|"
         +- For Each Excel Row (Respostas, colunas A..K)
         |   +- If / Else If: ja tem status > texto curto > bairro
         |   |    > categoria > coordenada > dado pessoal > alerta
         |   |    > duplicado (cada ramo: Write Cell do status, col. J)
         |   +- Else: Use Browser (Edge, Portal Zonari)
         |        +- Type Into x6 (bairro, categoria, data,
         |        |    latitude, longitude, texto)
         |        +- Click "Registrar"
         |        +- Get Text do protocolo ZN-NNNN
         |        +- Write Cell: protocolo (K) e status (J)
         +- Use Browser: Click "Exportar" (baixa o CSV)
 +- Message Box: resumo da execucao
```

**Regras de triagem**, na ordem em que são avaliadas (o primeiro motivo que falha vence): relato já com status (pulado, o que torna a reexecução idempotente), texto curto (menos de 15 caracteres), bairro inválido (26 bairros, comparados em maiúsculas e sem acento), categoria inválida (6 categorias), coordenada inválida ou fora da caixa de São Paulo, possível dado pessoal no texto (menção a `cpf`, `telefone`, `whats`), palavra de alerta (termos agressivos, em respeito ao tom "atenção") e duplicado (mesmo bairro normalizado e mesmo texto em minúsculas de um relato já registrado). Duplicados recebem o status `DUPLICADO` e não são reenviados.

**Resiliência, só com o permitido.** (1) Idempotência: o status na coluna J é a memória do robô e a planilha é salva a cada linha; reexecutar pula o que já foi feito e só refaz `FALHA NO ENVIO` (comportamento checado na simulação; no Studio, a confirmar). (2) Validação antes de digitar: as regras rodam antes de abrir o navegador. (3) Conferência do envio: o portal zera o protocolo a cada clique em Registrar, então protocolo vazio no Get Text vira `FALHA NO ENVIO`, refeita na próxima execução. (4) Propriedades das atividades de UI: `Timeout`, `ContinueOnError` e verificação (Verify) em Type Into, Click e Get Text.

**LGPD.** Nome, telefone e CPF ficam nas colunas B, C e D, que o robô nunca lê nem digita: o dado pessoal não sai da planilha. Relato cujo texto cita CPF ou telefone vai para `REVISAO: possivel dado pessoal` e não é enviado ao portal. Todos os dados de teste são fictícios (CPFs inválidos, telefones `(11) 90000-00NN`).

![Main.xaml no UiPath Studio](prints/studio_main.png)

![Card Use Browser com Type Into, Click e Get Text](prints/studio_navegador.png)

![Execução: Portal Zonari com os relatos registrados e os protocolos](prints/execucao_portal.png)

![Planilha após a execução, com status (J) e protocolo (K)](prints/planilha_resultado.png)

![Message Box com o resumo final](prints/resumo_messagebox.png)

**Resultado esperado da execução** (`referencia/esperado/resumo_execucao.txt`, gerado pelas mesmas regras em Python com semente fixa, para comparar com o Message Box do Studio):

```
{{resumo}}
```

Em resumo: 38 relatos lidos, 18 aprovados (`ZN-0001` a `ZN-0018`), 17 enviados à revisão e 3 duplicados, sem falhas. Conferência linha a linha em `referencia/esperado/status_esperado.csv`.

## 6. Integração com o MVP e o pipeline de Dados

O Portal Zonari tem o botão **Exportar**, que baixa `relatos_aprovados.csv` com o esquema `relato_id,bairro,latitude,longitude,categoria,data,texto,confirmacoes` (UTF-8 sem BOM, `confirmacoes` = 1), idêntico ao de `Entregaveis/Dados/amostras/relatos_ficticios.csv`. O pipeline de Dados lê esse arquivo em `raw.carregar_relatos` (pasta definida por `ZONARI_AMOSTRAS_DIR`), cruza os relatos com os hexágonos H3 na camada gold e alimenta o export de atenção usado pelo MVP e pela IA Generativa.

Para plugar: copiar o CSV baixado para a pasta `amostras/` do pipeline com o nome `relatos_ficticios.csv` (ou apontar `ZONARI_AMOSTRAS_DIR` para uma pasta com o arquivo renomeado) e rodar a task `raw_relatos`. Os ids `ZN-NNNN` não colidem com os `rel-NNNN` da amostra. Relatos `REVISAO` e `DUPLICADO` ficam só na planilha, como lista de trabalho do moderador. Quando o MVP real existir, basta trocar a URL do portal (variável `urlPortal` do `Main.xaml`) pela dele e reindicar os seletores. Assim o robô é o primeiro elo da cadeia: relato do morador, triagem, Portal Zonari, hexágono H3 e mapa de atenção.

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

Riscos principais: baixo volume (usar Community, revisar no ponto de virada), mudança de layout da planilha ou dos `id` do portal (conferência do protocolo e reindicação do alvo), dado pessoal que escapa da heurística de palavras-chave (revisão humana e testes com amostras sintéticas), palavras de alerta mal calibradas (lista versionada, dúvida vai à revisão) e robô virar dívida quando o app tiver backend (tratar como solução tática).

## 8. Limitações e próximos passos

- O `Main.xaml` foi gerado por script e nunca foi aberto no UiPath Studio. Verificado: XML bem formado, prefixos e referências, variáveis, só atividades da lista, propriedades e enums contra os pacotes oficiais, expressões compiladas com VB real e o fluxo traduzido do XAML executado contra Excel e portal simulados (38 linhas, 0 divergências em relação a `regras.py`). O portal foi testado no Chromium (Playwright). Só a execução no Studio confirma: seletores no Edge real, atributo `Timeout` em segundos, `Excel.Sheet("x").Range(...)`, `Assign` em forma de atributo, `Double.TryParse` com variável por referência e carga do XAML no designer. Os prints do Studio e da execução (marcados PENDENTE) são a evidência dessa execução, a ser feita pelo aluno.
- Por restrição didática (só componentes dados em aula), o robô não usa Try Catch, Retry Scope nem Log Message. Próximo passo de robustez: Retry Scope na abertura da planilha, Try Catch por relato e logs estruturados.
- Volume, AHT e taxas de exceção e erro são estimativas do piloto; medir com o resumo da execução e recalcular o business case.
- A heurística de dado pessoal (palavras-chave) não cobre todo texto livre, e a lista de palavras de alerta exige manutenção.
- O robô depende do layout da planilha, do Excel instalado e dos `id` do portal.
- Próximos passos: agendar a execução diária no Orchestrator, ligar a saída direto ao pipeline de Dados e substituir o robô por validação no backend quando o portal tiver API.

## Vídeo da solução

{{link_video}}
