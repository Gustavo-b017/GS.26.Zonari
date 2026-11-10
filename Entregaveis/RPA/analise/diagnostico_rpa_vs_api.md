# Diagnóstico: RPA ou API/integração nativa?

Critérios do material de aula (`criterios.viabilidade.tecnica`, `criterios.processo.bom.para.automatizar`, `processo.inviavel.para.rpa`)
aplicados a dois processos do Zonari. Assessment da triagem em `assessment/resultado_calculado.md`; números em `business_case/business_case.md`.

## 1. Os dois candidatos
| | Triagem de relatos de moradores | Download dos BOs da SSP-SP |
|---|---|---|
| O que é | Validar, anonimizar, deduplicar e separar relatos de formulário/planilha antes de alimentar o Zonari | Baixar as planilhas públicas de ocorrências da SSP-SP |
| Quem faz hoje | Moderador voluntário, à mão | Código Python/HTTP no pipeline de Dados (`Entregaveis/Dados/zonari_dados/extrair*`) |
| Interface disponível | Formulário/planilha (sem API própria, o app ainda não tem backend de relatos) | URL de download estável, acesso HTTP direto |

## 2. Matriz de critérios
| Critério (fonte) | Triagem de relatos | Download SSP-SP |
|---|---|---|
| Baseado em regras (eliminatória) | Sim: bairro/categoria válidos, caixa de SP, tamanho, regex de CPF/telefone, palavras de alerta; o que for ambíguo vai à revisão humana | Sim, mas trivial (baixar arquivo) |
| Entrada digital e estruturada (eliminatória) | Digital e estruturada (campos fixos; só o texto é livre) | Digital e estruturada |
| Estabilidade em 6 meses (adiamento) | Muito pequena no processo, nenhuma nos aplicativos (planilha/CSV) | Estável, mas a SSP pode mudar layout/URL |
| Estrutura de dados (peso 40%) | 80% ou mais estruturado: 0 | Estruturado |
| Decisões (peso 30%) | Simples sim/não: 0,2 | Linear: 0,1 |
| Etapas (10%) | 10 a 15: 0,2 | Menos de 10: 0,1 |
| Aplicativos (10%) | 2 a 3: 0,3 | 1: 0,1 |
| Máquina virtual / OCR | Não / não: sem multiplicador | Não / não |
| **Esforço (assessment)** | **11%: Low Effort** | Low Effort (se fosse avaliado) |
| Alto volume e repetitivo (bom candidato) | Sim: 80 relatos/dia, diário | Não: 1 download por ciclo do pipeline, volume de execuções baixo |
| Muito uso de sistemas / interface sem API | Sim: o formulário/planilha é a única interface | Não: existe interface programática (HTTP) |
| Erro manual frequente | Sim (digitação, dado pessoal esquecido) | Não |
| Tempo operacional alto | 5,3 h/dia | Segundos, por script |
| Sinais de inviável (decisão 100% humana, fluxo mutável, dado não estruturado) | Nenhum forte; julgamento fica só nas exceções | Nenhum |
| **Benefício (assessment)** | **83%: High Benefit**, 0,67 FTE, 1.151 h/ano | Praticamente nulo: já automatizado |

## 3. Conclusão por processo
**Download SSP-SP: não é caso de RPA.** Existe interface programática; um robô de tela/arquivo seria mais frágil, mais caro (licença,
máquina do robô) e mais lento que `requests` em Python dentro do pipeline. Integração direta (HTTP) é a solução certa e já está implantada.
O processo passa nos filtros técnicos, mas falha no que o material pede para confirmar: não há trabalho humano repetitivo a eliminar.

**Triagem de relatos: RPA é adequado hoje.** Regras claras, dado estruturado, alto volume, trabalho humano repetitivo e, principalmente,
nenhuma API: moradores e associações só dispõem do formulário/planilha. O robô entra exatamente nessa lacuna e deixa o julgamento
(o que é ambíguo, o que pode ofender o tom "atenção") com o moderador, na fila de exceções.

## 4. Avaliação crítica: RPA é solução tática
- RPA é a ponte enquanto o relato entra por planilha. Com o app próprio (formulário no app, backend, banco), a validação nativa no
  backend faz o mesmo de forma mais robusta: schema e checagem de bairro/categoria/coordenada no cadastro, máscara de dados pessoais
  antes de gravar, deduplicação por consulta ao banco e rejeição imediata com mensagem ao morador. Nesse cenário o robô vira custo
  sem benefício e deve ser desligado.
- Justificam o RPA agora: prazo (entrega acadêmica), ausência de backend de relatos, e custo zero no piloto (UiPath Community).
  Com licença comercial, o payback é de cerca de 10 meses e o retorno do 1º ano é pequeno (ver business case): não é decisão óbvia.
- Pontos de atenção do robô: acoplado ao layout da planilha (muda coluna, quebra), regex de CPF/telefone não cobre todo dado pessoal
  em texto livre (por isso a revisão humana), e as palavras de alerta exigem manutenção de lista.
- Reaproveitamento: as regras do robô (validações, máscaras, esquema `relato_id,bairro,latitude,longitude,categoria,data,texto,confirmacoes`)
  são a especificação das validações do backend futuro; nada se perde na migração.

## 5. Decisão
Automatizar a **triagem de relatos** com UiPath (`ZonariTriagemRelatos`); manter o **download da SSP-SP** em Python/HTTP;
planejar a substituição do robô por validação nativa quando o backend de relatos existir.
