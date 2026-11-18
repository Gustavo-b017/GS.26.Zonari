# Mapa do Problema

> **CP1 — Mapa do Problema** · Startup Yamanashi · Turma 4ESPR · Entrega 23/08/2026 (refeita em 16/09/2026)

## Contexto

O ICP é a operação de hospedagem de 5 a 30 unidades habitacionais (UHs) — pousada, chalé,
bangalô ou hotel independente — em destino de natureza/interior, com gestão familiar ou
equipe enxuta e multifuncional (a mesma pessoa recebe, limpa, cobra e responde WhatsApp).
Conectividade é instável (link único, quedas frequentes) e a demanda é fortemente sazonal,
concentrando picos de ocupação e de erro operacional nos mesmos dias.

Nosso acesso a este problema não vem de pesquisa de mercado, vem de campo: o produto já roda
em produção numa operação-âncora — uma hospedagem boutique no interior do Tocantins — que
usamos como fonte de observação direta de rotina, dado e falha real. Não nomeamos essa
operação nem qualquer pessoa dela; ela ilustra o ICP, não o substitui. As 7+ entrevistas do
CP2 (ver `05-preparacao-entrevistas.md`) existem justamente para checar se a dor observada
num piloto se generaliza para o segmento.

## Jornada atual — do contato à saída do hóspede

| Etapa | Como é feito hoje | Onde mora o dado | Ponto de falha |
|---|---|---|---|
| 1. Chegada do contato/lead | WhatsApp, telefone, formulário de site ou OTA | Conversa de WhatsApp, sem registro estruturado | Lead sem dono, sem histórico, resposta depende de quem viu a mensagem primeiro |
| 2. Consulta de disponibilidade e preço | Dono/recepção olha planilha ou calendário de papel e decide preço de cabeça | Planilha/agenda, memória do dono | Disponibilidade divergente entre canais; preço inconsistente entre atendimentos — o produto resolve com calendário único e preço recalculado no servidor |
| 3. Fechamento e sinal/pagamento | Combinado por WhatsApp, comprovante de PIX enviado por foto | Print de conversa, extrato bancário à parte | Reserva sem conflito de data não é garantida — o produto bloqueia overbooking por constraint de banco, não por atenção humana |
| 4. Cadastro do hóspede e documentos | CPF e dados anotados à mão ou digitados depois, de memória | Caderno, planilha, ficha de papel | Documento incompleto/ilegível, sem validação — o produto exige CPF com dígito verificador no cadastro |
| 5. Termo de responsabilidade/consentimento | Ficha impressa assinada na chegada, ou nem existe | Papel arquivado (ou não arquivado) | Termo em papel não prova autoria nem integridade — o produto gera assinatura eletrônica com hash, IP, timestamp de servidor e cadeia de prova |
| 6. Check-in | Recepção confere manualmente reserva, pagamento e documento | Múltiplas fontes cruzadas na hora | Erro de conferência sob pressão, sem painel único do que falta |
| 7. Durante a estadia (frigobar, serviços, comandas) | Anotado em papel na porta do quarto ou de memória | Ficha de consumo em papel, às vezes perdida | Item consumido e não lançado — o produto tem comanda vinculada à reserva, sem depender de anotação manual |
| 8. Check-out e cobrança do consumo | Soma manual da comanda de papel na saída | Papel, calculadora | Cobrança menor que o consumo real por esquecimento ou letra ilegível |
| 9. Fechamento de caixa do dia | Contagem manual de dinheiro/PIX do dia | Caderno de caixa ou planilha | Caixa não bate, sem rastro de quem sangrou/suprou — o produto tem caixa físico com abertura, sangria, suprimento e fechamento auditável |
| 10. Lançamento de nota/despesa e estoque | Nota física guardada para lançar depois, se lançar | Pasta de notas fiscais físicas | Nota perdida, despesa não lançada, estoque não baixado — o produto lê a nota por chave/XML ou foto e gera despesa + estoque numa transação |
| 11. Fechamento do mês e apuração de resultado | Reconstrução manual de receita e despesa em planilha, no fim do mês | Múltiplas planilhas desencontradas | Decisão de preço e de corte de custo feita tarde e sem base — o produto calcula ocupação, ADR, RevPAR e DRE direto do banco |

## Alternativas e gambiarras de hoje

| Alternativa | Como é usada | O que ela resolve | O que ela deixa quebrado | Custo |
|---|---|---|---|---|
| Planilha Excel/Google Sheets | Calendário de reservas, controle financeiro, estoque | Visualização simples, custo zero de licença | Sem trava contra overbooking, sem trilha de auditoria, quebra com concorrência (dois editando ao mesmo tempo) | Tempo de digitação e reconciliação manual |
| Caderno/agenda de papel | Reservas, comandas de consumo, caixa | Funciona sem internet, familiar para a equipe | Não soma, não cruza dado, se perde ou molha, não escala com o volume | Retrabalho de transcrição, risco de perda física |
| WhatsApp como sistema de registro | Combinação de reserva, envio de comprovante, cobrança de consumo | Canal que o hóspede já usa, resposta rápida | Não é banco de dados — informação se perde na rolagem, sem busca estruturada | Tempo de garimpo de conversa antiga |
| Calendário compartilhado (Google Calendar etc.) | Marcar datas ocupadas | Visão de disponibilidade entre pessoas | Não guarda preço, hóspede, pagamento — só a data | Reconciliação manual com outros registros |
| Canais/OTA com extranet própria | Reserva feita pela plataforma (ex.: OTA de grande porte) | Alcance de novos hóspedes | Preço e disponibilidade não sincronizam automaticamente com o resto da operação; comissão sobre a diária | Comissão por reserva (hipótese: percentual a confirmar — não medimos) |
| PMS de mercado genérico | Sistema de gestão hoteleira pronto | Cobre reserva e parte do financeiro | Caro e complexo para 5-30 UHs; setup pensado para redes maiores, sem os módulos operacionais do dia a dia enxuto | Mensalidade mais alta (hipótese: a confirmar nas entrevistas) e curva de aprendizado |
| ERP genérico | Financeiro e estoque de propósito geral | Cobre parte de contabilidade | Não modela hospedagem (sem UH, sem diária, sem check-in/out); exige adaptação cara | Custo de customização e de consultoria |
| "Está tudo na cabeça do dono" | Preço, disponibilidade e prioridade decididos de memória | Flexibilidade total, decisão instantânea | Não escala, não sobrevive a férias/doença do dono, sem rastreabilidade nenhuma | Dependência de uma única pessoa (ver impacto abaixo) |

O concorrente direto do produto não é outro software de gestão — é a planilha, o caderno e o
WhatsApp já em uso. Qualquer hipótese de adoção (H4) precisa vencer essas alternativas
gratuitas e já dominadas pela equipe, não apenas um PMS caro.

## Impactos e custos

| Impacto | Frequência | Intensidade | Como se manifesta | Como medimos na entrevista |
|---|---|---|---|---|
| Overbooking e conflito de reserva | Média | Alta | Duas reservas na mesma UH/data, hóspede recusado na chegada | Pedir episódio concreto dos últimos 90 dias, com data e desfecho |
| Retrabalho de digitação em múltiplos lugares | Alta | Média | Mesmo dado de hóspede/reserva digitado em planilha, WhatsApp e caderno | Pedir para contar quantos lugares o mesmo dado é digitado hoje |
| Dado do hóspede incompleto/ilegível (exposição a LGPD) | Alta | Média | CPF errado, ficha sem assinatura, documento sem base legal para tratamento | Pedir para mostrar uma ficha real preenchida |
| Consumo de frigobar/serviço não cobrado | Alta | Média | Item consumido não lançado na comanda, hóspede sai sem pagar | Pedir estimativa de quanto deixam de cobrar por mês (valor, não percentual de mercado) |
| Termo em papel sem valor probatório | Média | Alta | Disputa sobre dano/excedente sem prova de autoria — cláusula real do piloto: multa de R$ 1.000,00 por pessoa/dia excedente e 20-30% por descumprimento de regra, ambas inexequíveis sem assinatura com cadeia de prova | Perguntar se já tentaram cobrar multa contratual e o que aconteceu |
| Caixa que não bate | Média | Média | Diferença entre dinheiro contado e dinheiro esperado no fechamento do dia | Perguntar com que frequência o caixa fecha diferente do esperado |
| Nota fiscal perdida e despesa não lançada | Média | Média | Nota física extraviada, despesa e estoque desatualizados | Perguntar se já perderam nota fiscal e o que isso causou |
| Decisão de preço por intuição, sem ocupação/ADR/RevPAR | Alta | Alta | Preço definido "de cabeça", sem base em ocupação real ou comparação de período | Perguntar como decidiram o último ajuste de preço |
| Dependência de uma única pessoa (o dono) | Alta | Alta | Operação trava quando o dono viaja, adoece ou não está por perto | Perguntar o que acontece quando o dono se ausenta |

Frequência e intensidade acima são qualitativas (alta/média/baixa), declaradas pelo grupo a
partir da observação no piloto — não são estatística de mercado. As entrevistas do CP2 vão
confirmar ou recalibrar cada linha.

## Recorte do problema

De todas essas dores, o MVP ataca primeiro a **fragmentação do dado operacional**: reserva,
hóspede, consumo e caixa vivendo em lugares diferentes, sem uma fonte única de verdade. É a
raiz que explica overbooking, retrabalho, consumo não cobrado e caixa que não bate ao mesmo
tempo — resolver a fragmentação resolve várias dores de uma vez. É exatamente o enunciado de
H1: se essa dor não for frequente e intensa o suficiente no segmento, não há negócio a
construir em cima dela.

## O que ainda não sabemos

- Se a dor observada no piloto se repete nas outras operações do ICP, ou é peculiaridade de
  um caso.
- Quanto tempo por semana o dono/gestor médio perde reconciliando planilha, caderno e
  WhatsApp (só entrevista responde; não estimamos número aqui).
- Se o custo de troca (H4) é maior que o incômodo atual — pode ser que a dor exista mas não
  seja suficiente para motivar migração.
- Quem de fato decide a compra em operações de porte diferente do piloto (H3).
- Se existe concorrência direta de PMS já em uso em parte do ICP, e com qual grau de
  satisfação.

Todas essas perguntas são endereçadas no roteiro de `05-preparacao-entrevistas.md`.

## Checklist do professor

- [x] Jornada atual do cliente diante do problema — seção "Jornada atual — do contato à saída do hóspede"
- [x] Alternativas e "gambiarras" usadas hoje — seção "Alternativas e gambiarras de hoje"
- [x] Impactos e custos do problema (frequência e intensidade) — seção "Impactos e custos"
