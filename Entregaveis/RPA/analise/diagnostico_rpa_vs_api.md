# Diagnóstico: RPA ou API/integração nativa?

Critérios do material de aula (`criterios.viabilidade.tecnica`, `criterios.processo.bom.para.automatizar`, `processo.inviavel.para.rpa`)
aplicados a dois processos do Zonari. Assessment da triagem em `assessment/resultado_calculado.md`; números em `business_case/business_case.md`.

## 1. Os dois candidatos
| | Triagem de relatos de moradores | Download dos BOs da SSP-SP |
|---|---|---|
| O que é | Validar, deduplicar e separar relatos de planilha e registrar os válidos no Portal Zonari (tela de moderação do MVP) antes de alimentar o pipeline | Baixar as planilhas públicas de ocorrências da SSP-SP |
| Quem faz hoje | Moderador voluntário, à mão | Código Python/HTTP no pipeline de Dados (`Entregaveis/Dados/zonari_dados/extrair*`) |
| Interface disponível | Planilha Excel e interface web (Portal Zonari) operada pela tela; sem API própria, o MVP ainda não tem backend de relatos | URL de download estável, acesso HTTP direto |

## 2. Matriz de critérios
| Critério (fonte) | Triagem de relatos | Download SSP-SP |
|---|---|---|
| Baseado em regras (eliminatória) | Sim: bairro/categoria válidos, caixa de SP, tamanho, indício de dado pessoal (cpf, telefone, whats) e palavras de alerta; o que for ambíguo vai à revisão humana | Sim, mas trivial (baixar arquivo) |
| Entrada digital e estruturada (eliminatória) | Digital e estruturada (campos fixos; só o texto é livre) | Digital e estruturada |
| Estabilidade em 6 meses (adiamento) | Muito pequena no processo, nenhuma nos aplicativos (planilha/CSV) | Estável, mas a SSP pode mudar layout/URL |
| Estrutura de dados (peso 40%) | 80% ou mais estruturado: 0 | Estruturado |
| Decisões (peso 30%) | Simples sim/não: 0,2 | Linear: 0,1 |
| Etapas (10%) | 10 a 15: 0,2 | Menos de 10: 0,1 |
| Aplicativos (10%) | 2 a 3: 0,3 | 1: 0,1 |
| Máquina virtual / OCR | Não / não: sem multiplicador | Não / não |
| **Esforço (assessment)** | **11%: Low Effort** | Low Effort (se fosse avaliado) |
| Alto volume e repetitivo (bom candidato) | Sim: 80 relatos/dia, diário | Não: 1 download por ciclo do pipeline, volume de execuções baixo |
| Muito uso de sistemas / interface sem API | Sim: planilha e portal web só têm interface de tela | Não: existe interface programática (HTTP) |
| Erro manual frequente | Sim (digitação, dado pessoal esquecido) | Não |
| Tempo operacional alto | 5,3 h/dia | Segundos, por script |
| Sinais de inviável (decisão 100% humana, fluxo mutável, dado não estruturado) | Nenhum forte; julgamento fica só nas exceções | Nenhum |
| **Benefício (assessment)** | **83%: High Benefit**, 0,67 FTE, 1.151 h/ano | Praticamente nulo: já automatizado |

## 3. Conclusão por processo
**Download SSP-SP: não é caso de RPA.** Existe interface programática; um robô de tela/arquivo seria mais frágil, mais caro (licença,
máquina do robô) e mais lento que `requests` em Python dentro do pipeline. Integração direta (HTTP) é a solução certa e já está implantada.
O processo passa nos filtros técnicos, mas falha no que o material pede para confirmar: não há trabalho humano repetitivo a eliminar.

**Triagem de relatos: RPA é adequado hoje.** Regras claras, dado estruturado, alto volume, trabalho humano repetitivo e, principalmente,
nenhuma API: o portal ainda não expõe API e os relatos chegam em planilha. O robô entra exatamente nessa lacuna (Use Browser: Type Into, Click, Get Text no portal) e deixa o julgamento
(o que é ambíguo, o que pode ofender o tom "atenção") com o moderador, nos relatos marcados `REVISAO`/`DUPLICADO`.

## 4. Avaliação crítica: RPA é solução tática
- O portal é do próprio projeto: o robô digita numa tela que o próprio autor controla, o que é um sinal de que RPA é solução tática. Quando o
  MVP tiver backend, a validação nativa no cadastro (schema, bairro/categoria/coordenada, dado pessoal, deduplicação por consulta ao
  banco, rejeição imediata com mensagem ao morador) substitui o robô, que passa a ser custo sem benefício e deve ser desligado.
- Justificam o RPA agora: prazo (entrega acadêmica), ausência de backend de relatos, e custo zero no piloto (UiPath Community).
  Com licença comercial, o payback é de cerca de 10 meses e o retorno do 1º ano é pequeno (ver business case): não é decisão óbvia.
- Pontos de atenção do robô: acoplado ao layout da planilha (muda coluna, quebra) e aos `id` dos elementos do portal (seletores), a heurística de dado pessoal
  não cobre todo texto livre (por isso a revisão humana), as palavras de alerta exigem manutenção de lista, e Try Catch/Retry Scope
  não foram usados por restrição didática (só componentes dados em aula).
- Reaproveitamento: as regras do robô (validações, esquema `relato_id,bairro,latitude,longitude,categoria,data,texto,confirmacoes`)
  são a especificação das validações do backend futuro; nada se perde na migração.

## 5. Decisão
Automatizar a **triagem de relatos** com UiPath (`ZonariTriagemRelatos`); manter o **download da SSP-SP** em Python/HTTP;
planejar a substituição do robô por validação nativa quando o backend de relatos existir.
