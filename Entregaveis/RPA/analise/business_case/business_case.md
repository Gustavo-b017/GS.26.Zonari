# Business case: triagem de relatos de moradores (Zonari)

Números gerados por `gerar.py` (premissas na seção 7). Processo avaliado em `../assessment/` (Low Effort, High Benefit, 0.67 FTE).
Diagramas em `../bpm/`; diagnóstico RPA vs. API em `../diagnostico_rpa_vs_api.md`.

## 1. Dor
Moradores e associações de bairro enviam relatos por formulário. Hoje um moderador voluntário copia cada relato, procura duplicados,
apaga dados pessoais (nome, CPF, telefone, inclusive escritos no texto), confere bairro, categoria e coordenada, decide publicar ou
segurar e digita o relato no Portal Zonari (tela de moderação do MVP). São 80 relatos/dia x 4 min = 5.3 h/dia
de trabalho repetitivo, com erro humano (5%) e risco LGPD quando um CPF escapa para o mapa público.

## 2. Benefícios
- Tempo: 83% do trabalho sai do moderador (1.151 h/ano liberadas, 96 h/mês); ele só revisa a fila de exceções.
- LGPD: nome, CPF e telefone nunca saem da planilha (o robô só digita 6 campos não pessoais) e texto com indício de dado pessoal vai à revisão, sempre pela mesma regra.
- Tempo de publicação: a triagem roda todo dia no mesmo horário, sem depender da disponibilidade do voluntário.
- Padronização: mesmas regras (bairro, categoria, caixa geográfica de SP, tamanho do texto, palavras de alerta) para todo relato.
- Rastreabilidade: status e protocolo `ZN-NNNN` gravados por relato na própria planilha e resumo em Message Box por execução; duplicados são marcados `DUPLICADO` e não enviados.

## 3. Sistemas, FTE, frequência e tempo
| Item | Valor |
|---|---|
| Sistemas | Planilha Excel de relatos (entrada e resultado) e Portal Zonari no navegador (interface web, operada pela tela): 2 a 3 aplicativos |
| Frequência | Diária (execução agendada) |
| Volume | 80 relatos/dia (1.733/mês) |
| Tempo manual (AHT) | 4 min/relato = 5.3 h/dia = 1.387 h/ano |
| FTE | 0.67 (assessment: 80 x 4 ÷ 60 ÷ 8 por dia útil) |
| Horas liberadas | 1.151 h/ano (0.55 FTE) |

## 4. Custo anual As-Is x To-Be
Valor-hora do moderador = R$ 2.800 x (1 + 70% de encargos) ÷ 160 h = **R$ 29,75/h**.

| | As-Is | To-Be A (UiPath Community, piloto) | To-Be B (licença comercial) |
|---|---|---|---|
| Moderador (horas restantes/exceções) | R$ 41.253 | R$ 7.013 | R$ 7.013 |
| Licença do robô | n/a | R$ 0 | R$ 16.800 |
| Manutenção (4 h/mês a R$ 60/h) | n/a | R$ 2.880 | R$ 2.880 |
| **Total recorrente/ano** | **R$ 41.253** | **R$ 9.893** | **R$ 26.693** |
| Investimento inicial (desenvolvimento) | n/a | R$ 4.800 (80 h x R$ 60) | R$ 12.000 (porte Pequeno do material) |

Ressalva honesta: hoje o moderador é voluntário, então o "custo As-Is" é custo de oportunidade (quanto custaria contratar esse tempo),
não desembolso. O ganho real é capacidade e prazo de publicação; o financeiro abaixo mostra o que valeria se o trabalho fosse pago.

## 5. ROI e payback
Fórmulas do material (`calculo.roi.rpa`): bruta = horas liberadas/mês x valor-hora; líquida = bruta - licença - manutenção;
ano 1 = líquida x 12 - investimento; payback = investimento ÷ líquida; ROI = retorno líquido ÷ (investimento + custo recorrente).
Economia bruta mensal: **R$ 2.853** (95.9 h x R$ 29,75).

| Métrica | A: Community (piloto) | B: licença comercial |
|---|---|---|
| Economia líquida mensal | R$ 2.613 | R$ 1.213 |
| Payback | 1.8 meses | 9.9 meses |
| Retorno líquido 1º ano | R$ 26.560 | R$ 2.560 |
| **ROI 1º ano** | **346%** | **8%** |
| Retorno líquido em 3 anos | R$ 89.281 | R$ 31.681 |
| **ROI 3 anos (acumulado)** | **664%** | **45%** |

Sensibilidade: com o valor-hora de referência do material (R$ 60/h) no cenário B, economia bruta R$ 5.755/mês,
líquida R$ 4.115/mês, payback 2.9 meses, ROI 1º ano 118%.
Leitura: o cenário B é o conservador. O piloto acadêmico roda no cenário A.

## 6. Ponto de virada de volume
Valor de cada relato automatizado = 4 min x R$ 29,75/h x 83% = R$ 1,65.
Volume mínimo = (licença + manutenção + investimento ÷ prazo) ÷ valor por relato (fórmula de `ponto.de.virada.volume`).

| Objetivo | A: Community | B: licença comercial |
|---|---|---|
| Sem prejuízo mensal | 146/mês (7/dia) | 996/mês (46/dia) |
| Payback em 24 meses | 267/mês (12/dia) | 1.300/mês (60/dia) |
| Payback em 12 meses | 389/mês (18/dia) | 1.604/mês (74/dia) |

Volume do piloto: 1.733/mês (80/dia). Com licença comercial a folga é pequena (payback em 12 meses exige
~74/dia); abaixo disso o robô só se paga diluído em um portfólio de robôs.

## 7. Premissas (confirmar com a equipe)
- Volume 80/dia, AHT 4 min, frequência diária, 260 dias úteis: premissas do piloto, sem medição real (o app ainda não tem tráfego).
- Salário de assistente administrativo em SP de R$ 2.800 e encargos de 70%: premissa de mercado (o material de aula não traz esse cargo;
  `dados.cargo.salario.exemplo.xlsx` tem estagiário R$ 1.800 e analista júnior R$ 4.500). Referência alternativa do material: R$ 60/h.
- Licença comercial R$ 1,400/mês e investimento R$ 12,000: valores do material (`dados.roi.xlsx`, porte Pequeno para Low Effort),
  usados como proxy de UiPath Unattended + Orchestrator; preço real de mercado varia e deve ser cotado.
- Desenvolvimento 80 h e manutenção 4 h/mês a R$ 60/h: estimativa da equipe.
- Percentuais do assessment (exceções 15%, erros 5%): estimativas, não medidas.

## 8. Riscos e mitigação
| Risco | Mitigação |
|---|---|
| Baixo volume deixa o retorno marginal com licença comercial | Usar Community no piloto; revisar no ponto de virada; diluir em portfólio |
| Mudança no formato do formulário/planilha quebra o robô | Validar antes de digitar; conferir o protocolo devolvido pelo portal (`FALHA NO ENVIO` é refeito na execução seguinte); `Try Catch` não usado por restrição didática |
| Mascaramento deixa passar dado pessoal em texto livre | Palavras-chave (cpf, telefone, whats) no texto + fila de revisão humana + teste com amostras sintéticas |
| Falso positivo/negativo nas palavras de alerta | Lista versionada; relato duvidoso vai para revisão, nunca é descartado em silêncio |
| Volume real diferente do estimado | Medir com o resumo da execução e a coluna de status e recalcular este documento |
| Robô vira dívida quando o app tiver backend próprio | Tratar como solução tática; migrar a validação para o backend (ver diagnóstico) |

## 9. Benefícios não financeiros
LGPD (anonimização padronizada e auditável), menor tempo entre o relato e a publicação, padronização dos critérios de moderação,
rastreabilidade por log, e moderador voluntário dedicado a casos que exigem julgamento (tom "atenção", nunca "perigo").
