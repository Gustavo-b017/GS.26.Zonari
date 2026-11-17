## Resumo do projeto e ODS

**Produto:** Zonari, mapa de atenção por hexágono H3 que combina BOs públicos com relatos de moradores. **Cidadão:** morador de bairro urbano e associações de bairro. **Problema:** o relato do morador demora a chegar ao mapa porque um moderador voluntário confere e digita tudo à mão, com risco de dado pessoal (LGPD). **Proposta de valor:** um robô UiPath faz a triagem e o moderador só decide as exceções. **Disciplina:** Robotic Process Automation (Automação), um dos sete componentes do MVP.

**ODS conectados.** ODS 11 (Cidades e comunidades sustentáveis): relatos de moradores chegam mais rápido ao mapa do bairro e viram informação útil à comunidade. ODS 9 (Indústria, inovação e infraestrutura): automação de um processo que hoje é manual, com custo baixo (UiPath Community). ODS 10 (Redução das desigualdades): associações de bairro e moradores sem acesso a sistemas oficiais passam a ter o relato tratado do mesmo jeito, com os mesmos critérios.

## 1. Escolha do processo e jornada do cidadão

O Zonari mostra ao morador onde há mais registros de ocorrência por hexágono H3, combinando os BOs públicos da SSP-SP com relatos de moradores. O vocabulário do produto é "atenção", nunca "perigo". Os relatos chegam por formulário/planilha, de moradores e associações de bairro, e o app ainda não tem backend próprio para recebê-los.

**Jornada do cidadão.** O morador vê um problema (furto, iluminação, perturbação), envia o relato pelo formulário e espera vê-lo no mapa do bairro. Entre o envio e o mapa existe um gargalo: um moderador voluntário copia cada relato, procura duplicados, apaga dados pessoais (nome, CPF, telefone, inclusive escritos no texto), confere bairro, categoria e coordenada, decide publicar ou segurar e digita o relato no Portal Zonari (a tela de moderação do MVP), que alimenta o mapa. São cerca de 80 relatos por dia a 4 minutos cada (5,3 h/dia), com erro humano e risco de LGPD quando um CPF escapa para o mapa público.

**Processo escolhido: triagem de relatos de moradores.** É repetitivo, baseado em regras, de entrada digital e estruturada, e sem API disponível. O outro candidato avaliado, o download dos BOs da SSP-SP, foi descartado como caso de RPA (seção 3). O robô `ZonariTriagemRelatos` (UiPath Studio) lê a planilha, registra os relatos válidos no Portal Zonari pelo navegador e grava o resultado de volta na planilha, deixando ao moderador só as exceções.

## 2. Assessment do processo

Planilha oficial de assessment (Process Assessment Tool) preenchida com o processo. As respostas gravadas na coluna E:

{{tab:assessment/resultado_calculado.md:1}}

Resultado calculado (mesmas fórmulas do Excel, conferidas em Python):

{{tab:assessment/resultado_calculado.md:2}}

![Resultado da planilha de assessment (print do Excel): Low Effort, High Benefit, 1.151 horas/ano liberadas e 83% de redução de erros](prints/assessment.png)

![Assessment: respostas do processo (print do Excel)](prints/assessment_2.png)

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

**RPA como solução tática.** O Portal Zonari é do próprio projeto: o robô digita numa tela que o próprio autor controla, sinal claro de que RPA é a ponte e não o destino. Enquanto o MVP não tem backend de relatos, o RPA ocupa a lacuna: prazo curto, sem API e custo zero no piloto (UiPath Community). Quando o portal ganhar API e validação no backend (schema, checagem dos campos, dado pessoal e rejeição imediata com mensagem ao morador), isso substitui o robô, que deve ser desligado. As regras do robô viram a especificação do backend, então nada se perde. Pontos de atenção: acoplamento ao layout da planilha e aos `id` do portal, heurística de dado pessoal por palavras-chave, que não cobre todo texto livre (por isso há revisão humana), e o fato de o robô de aula cobrir só o núcleo da triagem (as conferências mais finas seguem com o moderador ou migram para o backend).

**Decisão:** automatizar a triagem com UiPath; manter o download da SSP-SP em Python/HTTP; planejar a troca do robô por validação nativa.

## 4. Modelagem BPM (As-Is e To-Be)

Os dois fluxos estão em BPMN 2.0 (`analise/bpm/as_is.bpmn` e `to_be.bpmn`, para abrir no Bizagi ou bpmn.io). Cada diagrama ocupa uma página em paisagem.

!![BPM As-Is: o moderador faz tudo à mão](../analise/bpm/as_is.png)

!![BPM To-Be: o robô faz a triagem, o moderador só revisa exceções](../analise/bpm/to_be.png)

Principais mudanças do As-Is para o To-Be:

- Leitura da planilha, validação do texto e digitação no portal passam do moderador para o robô, sempre pela mesma regra.
- A triagem do robô vira uma cadeia de 3 decisões simples (já tem status, texto curto, dado pessoal); o que falha recebe o status `REVISAO` com o motivo e nunca é descartado em silêncio.
- O robô registra os relatos válidos no Portal Zonari, lê o protocolo `ZN-NNNN` devolvido e grava status e protocolo na planilha; no fim exporta `relatos_aprovados.csv` no esquema do pipeline de Dados.
- A planilha do robô não tem coluna de nome, CPF ou telefone, e texto que cita dado pessoal vai para revisão: o robô só digita bairro, categoria, data, latitude, longitude e texto dos relatos válidos.
- O moderador deixa de digitar os relatos válidos e passa a decidir apenas os marcados `REVISAO`.

## 5. O robô no UiPath Studio

Projeto `ZonariTriagemRelatos` (UiPath Studio 26, Windows, VB), um único `Main.xaml` com 28 atividades. Lê `Data/Input/relatos_recebidos.xlsx` (uma aba `Respostas` com 12 relatos 100% fictícios; colunas `data`, `bairro`, `categoria`, `latitude`, `longitude`, `texto`, `status`, `protocolo`), registra os válidos no **Portal Zonari** (página web pública em `https://zonari-portal.vercel.app`, fonte em `robo/portal/index.html`, que faz o papel da tela de moderação do MVP) pelo Edge e grava `status` (coluna G) e `protocolo` (coluna H) de volta na planilha.

**Atividades usadas, e por quê só elas.** O trabalho só pode usar os componentes ensinados em aula, então o robô foi desenhado com esta lista fechada: Sequence, Assign, If / Else If, Use Excel File, For Each Excel Row, Write Cell, Use Browser (Edge), Type Into, Click, Get Text e Message Box. Não há sub-workflows, Try Catch, Retry Scope, Log Message, arquivos CSV nem Regex; só expressões simples (`Trim`, `ToLower`, `Contains`, `Length`). O robô é simples de propósito, para eu conseguir montar, explicar e defender cada passo.

**Estrutura do `Main.xaml`** (árvore do fluxo):

```
Main Sequence (variáveis: strTexto, strStatus, strProtocolo,
               intAprovados = 0, intRevisao = 0)
 +- Use Browser: Click "Limpar base" (zera o portal)
 +- Use Excel File (relatos_recebidos.xlsx)
 |   +- For Each Excel Row (aba Respostas, com cabeçalho)
 |       +- Assign: strTexto
 |       +- If / Else If
 |           +- texto curto: REVISAO + Write Cell (status)
 |           +- dado pessoal: REVISAO + Write Cell (status)
 |           +- Else: Use Browser (Edge, Portal Zonari)
 |                +- Type Into x6, Click "Registrar"
 |                +- Get Text do protocolo ZN-NNNN
 |                +- Write Cell: status (G) e protocolo (H)
 +- Use Browser: Click "Exportar" (baixa o CSV)
 +- Message Box: "Aprovados: X / Revisao: Y"
```

**Regras de triagem**, na ordem em que são avaliadas (a primeira que bate vence): (1) texto com menos de 15 caracteres vai para `REVISAO: texto curto`; (2) texto que cita `cpf`, `telefone`, `whats` ou `onze nove` vai para `REVISAO: dado pessoal`. Se nenhuma regra bate, o relato é registrado no portal e ganha `APROVADO` e o protocolo. O robô reinicia a cada execução: limpa o portal no início e regrava status e protocolo de todas as linhas, então pode ser rodado várias vezes com o mesmo resultado (12 lidos, 7 aprovados, 5 em revisão).

**Dois contadores.** `intAprovados` e `intRevisao` começam em 0 (valor padrão da variável) e o Message Box mostra os dois no fim.

**LGPD.** A planilha não tem coluna de nome, telefone ou CPF, e o robô nunca digita dado pessoal no portal: relato cujo texto cita CPF ou telefone vai para `REVISAO: dado pessoal`. Todos os dados de teste são fictícios.

![Main.xaml no UiPath Studio](prints/studio_main.png)

![Card Use Browser com Type Into, Click e Get Text](prints/studio_navegador.png)

![Execução: Portal Zonari com os relatos registrados e os protocolos](prints/execucao_portal.png)

![Planilha após a execução, com status (G) e protocolo (H)](prints/planilha_resultado.png)

![Message Box com o resumo final](prints/resumo_messagebox.png)

**Resultado esperado da execução** (calculado à parte com as mesmas regras, para comparar com o Message Box do Studio):

```
{{resumo}}
```

Em resumo: 12 relatos lidos, 7 aprovados (`ZN-0001` a `ZN-0007`) e 5 enviados à revisão (2 de texto curto e 3 de dado pessoal). Conferência linha a linha na pasta `robo/referencia/esperado` do .zip.

## 6. Integração com o MVP e o pipeline de Dados

O Portal Zonari tem o botão **Exportar**, que baixa `relatos_aprovados.csv` com o esquema `relato_id,bairro,latitude,longitude,categoria,data,texto,confirmacoes` (UTF-8 sem BOM, `confirmacoes` = 1), idêntico ao de `Entregaveis/Dados/amostras/relatos_ficticios.csv`. O pipeline de Dados lê esse arquivo em `raw.carregar_relatos` (pasta definida por `ZONARI_AMOSTRAS_DIR`), cruza os relatos com os hexágonos H3 na camada gold e alimenta o export de atenção usado pelo MVP e pela IA Generativa.

Para plugar: copiar o CSV baixado para a pasta `amostras/` do pipeline com o nome `relatos_ficticios.csv` (ou apontar `ZONARI_AMOSTRAS_DIR` para uma pasta com o arquivo renomeado) e rodar a task `raw_relatos`. Os ids `ZN-NNNN` não colidem com os `rel-NNNN` da amostra. Relatos `REVISAO` ficam só na planilha, como lista de trabalho do moderador. Quando o MVP real existir, basta trocar a URL do portal (no Use Browser do `Main.xaml`) pela dele e reindicar os seletores. Assim o robô é o primeiro elo da cadeia: relato do morador, triagem, Portal Zonari, hexágono H3 e mapa de atenção.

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

![Figura: one-pager do business case (slide do arquivo onepager.pptx, que também segue na pasta analise)](figuras/onepager.png)

Leitura: o piloto no cenário A se paga em menos de 2 meses. O cenário B é o conservador: payback de cerca de 10 meses e folga pequena sobre o ponto de virada (payback em 12 meses exige cerca de 74 relatos/dia). Ressalva honesta: o moderador hoje é voluntário, então o custo As-Is é custo de oportunidade; o ganho real é capacidade e prazo de publicação. Ganhos não financeiros: LGPD padronizada e auditável, menor tempo entre relato e publicação, critérios iguais para todos e moderador focado nos casos que pedem julgamento.

Riscos principais: baixo volume (usar Community, revisar no ponto de virada), mudança de layout da planilha ou dos `id` do portal (reindicação do alvo), dado pessoal que escapa da heurística de palavras-chave (revisão humana e testes com amostras sintéticas) e robô virar dívida quando o app tiver backend (tratar como solução tática).

## 8. Limitações e próximos passos

- O `Main.xaml` foi rodado por mim no UiPath Studio em 16/11/2026 e o CSV exportado ficou idêntico ao esperado (12 lidos, 7 aprovados, 5 em revisão). Os prints da execução, passo a passo, estão na seção 9. O portal também foi testado em navegador antes da execução.
- O robô cobre só o núcleo da triagem (texto curto, dado pessoal, registrar). Conferências mais finas dos relatos ficam com o moderador ou migram para a validação do backend; os percentuais do assessment (11% e 83%) valem para o processo manual completo, não para as 2 regras do robô.
- Por restrição didática (só componentes dados em aula), o robô não usa Try Catch, Retry Scope nem Log Message. Próximo passo de robustez: Retry Scope na abertura da planilha, Try Catch por relato, logs estruturados e conferir se o protocolo veio vazio.
- Volume, AHT e taxas de exceção e erro são estimativas do piloto; medir com o resumo da execução e recalcular o business case.
- A heurística de dado pessoal (palavras-chave) não cobre todo texto livre.
- O robô depende do layout da planilha, do Excel instalado e dos `id` do portal.
- Próximos passos: agendar a execução diária no Orchestrator, ligar a saída direto ao pipeline de Dados e substituir o robô por validação no backend quando o portal tiver API.

## 9. Evidências da execução, passo a passo

Prints da execução no UiPath Studio e no Portal Zonari, na ordem em que o robô trabalha: limpar o portal, ler a planilha, triar, registrar, exportar e resumir. Nos prints do Studio, a barra de status inferior foi recortada para não mostrar a conta do aluno.

![Etapa 1 de 17. Abre o portal no Edge (Use Browser - Edge (limpar portal)) e clica em Limpar base, para começar sem relatos antigos. Embaixo, as variáveis intAprovados e intRevisao, ambas Int32 com valor padrão 0.](prints/etapa_01_limpar_portal.png)

![Etapa 2 de 17. Abre a planilha relatos_recebidos.xlsx (Use Excel File) e percorre cada linha da aba Respostas, de A1 a H50 (For Each Excel Row - Respostas). Lê o texto do relato e começa a Triagem (If / Else If) com a condição strTexto.Length < 15.](prints/studio_main.png)

![Etapa 3 de 17. Primeira regra da triagem: texto com menos de 15 caracteres. O robô define o status da linha, soma um em revisão e grava o status na coluna G (Write Cell - status).](prints/etapa_03_triagem_texto_curto.png)

![Etapa 4 de 17. Segunda regra (Else If): o texto cita cpf, telefone, whats ou onze nove. Também marca revisão, soma um em revisão e grava o status na coluna G. Abaixo começa o ramo Registrar no portal.](prints/etapa_04_triagem_dado_pessoal.png)

![Etapa 5 de 17. Ramo Registrar no portal: abre o portal (Use Browser - Edge (Portal Zonari)) e digita o bairro da linha em Type Into 'Bairro' (CurrentRow.ByField("bairro").AsText).](prints/studio_navegador.png)

![Etapa 6 de 17. Continua o preenchimento do formulário: Type Into 'Categoria' com o campo categoria da linha, seguido do início de Type Into 'Data'.](prints/etapa_06_type_into_categoria.png)

![Etapa 7 de 17. Type Into 'Data' com o campo data da linha e Type Into 'Latitude' com o campo latitude.](prints/etapa_07_type_into_data_latitude.png)

![Etapa 8 de 17. Type Into 'Longitude' com o campo longitude da linha, seguido do início de Type Into 'Relato'.](prints/etapa_08_type_into_longitude_relato.png)

![Etapa 9 de 17. Type Into 'Relato' digita o texto do relato (strTexto) e Click 'Registrar' envia o formulário ao portal.](prints/etapa_09_relato_e_registrar.png)

![Etapa 10 de 17. Get Text 'Protocolo' lê o protocolo gerado pelo portal. Depois, o robô define o status da linha, soma um em aprovado e começa a gravar na planilha (Write Cell - status, coluna G).](prints/etapa_10_get_text_protocolo.png)

![Etapa 11 de 17. Fim do ciclo da linha: grava o status na coluna G (strStatus) e o protocolo na coluna H (Write Cell - protocolo, strProtocolo). Em seguida o laço passa para a próxima linha.](prints/etapa_11_write_cell_status_protocolo.png)

![Etapa 12 de 17. Depois do laço, abre o portal de novo (Use Browser - Edge (exportar)) e clica em Exportar, que baixa o CSV dos relatos aprovados.](prints/etapa_12_exportar_csv.png)

![Etapa 13 de 17. CSV relatos_aprovados.csv exportado pelo portal, aberto no VS Code: 7 relatos (ZN-0001 a ZN-0007), no esquema do pipeline de Dados.](prints/csv_exportado.png)

![Etapa 14 de 17. Atividade final, Message Box - resumo, com o texto "Aprovados: " & intAprovados.ToString & ... (os dois contadores).](prints/etapa_13_message_box_resumo.png)

![Etapa 15 de 17. Resultado no portal: Relatos registrados (7), com protocolos ZN-0001 a ZN-0007, bairro, categoria, data, latitude, longitude e relato, e os botões Exportar CSV e Limpar base.](prints/execucao_portal.png)

![Etapa 16 de 17. Fim da execução: o Message Box mostra Aprovados: 7 / Revisao: 5. O portal já está com o formulário limpo e o último protocolo é ZN-0007.](prints/resumo_messagebox.png)

![Etapa 17 de 17. Planilha relatos_recebidos.xlsx após a execução, com status (coluna G) e protocolo (coluna H) gravados pelo robô: 7 linhas APROVADO (ZN-0001 a ZN-0007) e 5 em REVISAO (texto curto ou dado pessoal).](prints/planilha_resultado.png)

## Vídeo da solução

{{link_video}}
