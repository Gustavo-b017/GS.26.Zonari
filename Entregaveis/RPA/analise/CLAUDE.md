# analise/ (RPA: assessment, BPM, business case, diagnóstico)

Análise da disciplina de RPA para o processo "Triagem de relatos de moradores" (robô UiPath `ZonariTriagemRelatos` em `../robo/`: Excel + Portal Zonari web via UI, só componentes de aula).

## O que há
- `assessment/`: `preencher.py` copia o modelo oficial (Process Assessment Tool) e grava só as respostas (coluna E) editando o XML do xlsx, para não perder as listas suspensas; gera `process_assessment_zonari.xlsx` e `resultado_calculado.md` (mesmas fórmulas em Python, para conferir com o Excel). O print oficial é tirado no Excel.
- `bpm/`: `modelos.py` (As-Is e To-Be como dados) + `desenhar.py` geram `as_is.bpmn`, `to_be.bpmn` (BPMN 2.0 com bpmndi, importáveis no Bizagi/bpmn.io) e os PNGs. Valida: todo caminho termina em fim, saídas de gateway exclusivo rotuladas. To-Be: lanes Morador, Robô UiPath, Portal Zonari (MVP), Moderador; ~2.400 px de largura. As-Is termina com o moderador digitando no portal.
- `business_case/`: `gerar.py` guarda as premissas (dict `P`) e gera `business_case.md` e `onepager.pptx` (a partir do modelo oficial da aula).
- `diagnostico_rpa_vs_api.md`: matriz de critérios, triagem (RPA, tática: o portal é nosso e o backend futuro a substitui) x download SSP-SP (HTTP).

## Regenerar
Python com openpyxl, python-pptx e matplotlib. `python assessment/preencher.py`, `python bpm/desenhar.py`, `python business_case/gerar.py`. Os modelos .xlsx/.pptx de origem ficam no material de aula, fora do repo: passar como argumento ou nas variáveis `ZONARI_MODELO_ASSESSMENT` / `ZONARI_MODELO_ONEPAGER` (sem modelo, o script avisa e sai).

## O que quebra
- Resposta do assessment diferente do texto exato de uma opção do Scorecard dá #N/A (o script aborta antes).
- Volume e frequência devem estar no mesmo período (80 relatos por dia com "Diariamente").
- O nome `Stability` do modelo aponta para E10 (vazia): a facilidade do Excel ignora a estabilidade; o MD registra os dois valores.
- Mudou o fluxo do robô: ajustar `bpm/modelos.py` (To-Be, hoje 2 regras e limpar portal no início), rodar `desenhar.py`. O assessment descreve o processo manual (10-15 etapas, decisões simples, 2-3 apps = Excel + navegador) e não depende das contagens do robô: 11% e 83% não mudam com ele. Try Catch/Retry Scope/Log não são usados (restrição didática); textos do business case que os citam estão em `business_case/gerar.py`.
- Mudou premissa de volume/custo: editar `P` em `gerar.py` (e E14/E15 em `preencher.py`) e regerar os três.
- Esquema do CSV de saída vem do pipeline de Dados (`Entregaveis/Dados`); alterá-lo exige ajustar robô e diagramas.
