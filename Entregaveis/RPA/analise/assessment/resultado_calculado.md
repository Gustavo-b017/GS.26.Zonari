# Resultado calculado do assessment (conferência com o Excel)

Gerado por `preencher.py`. Abra `process_assessment_zonari.xlsx` no Excel e compare com as células F28/E28, F29/E29, F12, E33.

## Respostas gravadas (coluna E)

| Célula | Pergunta | Resposta |
|---|---|---|
| E6 | Tipo de entrada | Digital e Estruturada |
| E7 | Estabilidade do processo (6 meses) | Mudança Muito Pequena |
| E8 | Estabilidade dos aplicativos | Nenhuma mudança esperada |
| E12 | Funcionários necessários hoje | 1 |
| E13 | Frequência | Diariamente |
| E14 | Volume por frequência (relatos/dia) | 80 |
| E15 | AHT (min/relato) | 4 |
| E16 | Erros humanos | 5% |
| E17 | Picos | Evento raro, difícil de prever, de curta duração |
| E18 | Etapas | De 10 a 15 etapas |
| E19 | Decisões | O processo envolve decisões simples (sim/não) |
| E20 | Casos não concluídos (exceções) | 15% |
| E21 | Aplicativos | De 2 a 3 aplicativos |
| E22 | Máquina virtual | Não |
| E23 | % digital | 100% |
| E24 | Entrada escaneada (OCR) | Não |
| E25 | % estruturado | 80% ou mais |

Todas as respostas de lista foram verificadas contra o texto exato das opções do Scorecard (sem #N/A).

## Resultados

| Resultado | Valor | Como |
|---|---|---|
| Facilidade de implementação (F28, como o Excel calcula) | **11.0% - Low Effort** | 10%·0.3 + 10%·0.2 + 30%·0.2 + 40%·0, estabilidade = 0 (ver observação) |
| Facilidade contando estabilidade (conferência) | 13.0% - Low Effort | soma 10%·0.2 |
| Benefício/adequação (F29) | **83.0% - High Benefit** | 100%·(1 - 15% - 50%·0 - 10%·0.2) |
| FTEs equivalentes (F12) | **0.667** | 260 · 80 · 4 ÷ 60 ÷ 8 ÷ 260 |
| Largura de banda liberada (E33) | **1,150.9 h/ano** | benefício · FTE · 260 · 8 |
| Redução de erros (E34) | 83.0% | = benefício |

## Observações para o print

- Estabilidade: o nome definido `Stability` do modelo aponta para E10 (célula vazia), não para F7/F8. Por isso a facilidade do Excel ignora a estabilidade (10% do peso). Com ela contada o resultado muda de 11.0% para 13.0%: a faixa continua Low Effort. Modelo mantido intacto.
- E30 (facilidade de desenvolvimento) compara com textos em inglês e mostrará a mensagem de CoE; ignorar, conforme a aula.
- Volume (80) e frequência (Diariamente) estão no mesmo período (dia).
- Se o Excel mostrar valores diferentes dos acima, a planilha de origem pode ter sido alterada; recalcule com F9.
