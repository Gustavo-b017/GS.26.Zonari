# Backlog de Hipóteses

> **CP1 — Backlog de Hipóteses** · Startup Yamanashi · Turma 4ESPR · Entrega 23/08/2026 (refeita em 16/09/2026)

## Como priorizamos

A leap-of-faith assumption do negócio é H1: se a fragmentação do dado operacional não for uma
dor frequente e intensa no segmento, não existe problema a resolver e nenhuma outra hipótese
importa. Ranqueamos as demais em ordem de risco decrescente cruzando dois eixos: **impacto se
a hipótese for falsa** (mata o negócio, mata a receita, ou só exige ajuste tático) e
**incerteza atual** (o quanto já observamos no piloto vs. o quanto é só suposição). H1 tem
impacto máximo e ainda não foi testada fora de um caso — por isso vem primeiro. H5 tem menor
incerteza relativa (o produto já mede a métrica) e impacto mais isolado — por isso vem por
último. "Hipótese sem critério de refutação é opinião com crachá": toda linha abaixo tem um
número que a mata.

## Backlog priorizado

| Código | Hipótese (resumo) | Tipo de risco | Impacto se falsa | Incerteza | Como testamos primeiro |
|---|---|---|---|---|---|
| H1 | Fragmentação do dado operacional é dor frequente e intensa no ICP | Problema | Inviabiliza o negócio inteiro | Alta — só observado em 1 piloto | Entrevista com donos/gestores e recepção sobre episódios reais dos últimos 90 dias |
| H2 | Dono paga preço na ordem de grandeza de R$ 12.000/ano por isso | Receita | Sem receita, sem negócio viável | Alta — número vem do Lean Canvas v1, não medido | Perguntar histórico de gasto real com PMS/ferramentas pagas |
| H3 | Dono/gestor decide a compra sozinho, ciclo curto, sem TI | Canal | Canal de venda errado, ciclo de venda longo demais | Média — plausível pelo porte, não confirmado fora do piloto | Perguntar quem decidiu a última compra de sistema/ferramenta paga |
| H4 | Operação aceita trocar planilha/caderno/PMS por sistema único | Adoção | Produto certo, ninguém migra | Média — depende do custo de troca percebido | Perguntar sobre trocas de ferramenta já feitas (ou tentadas e abandonadas) |
| H5 | Visão 360° com preço orientado a dado move ocupação/ADR/RevPAR de forma perceptível | Valor | Diferencial de valor não se sustenta | Baixa — produto já calcula a métrica, falta validar percepção do dono | Perguntar como o dono mede e reage a variação de ocupação/diária hoje |

## H1 — Dor de fragmentação

**Enunciado:** Para pousadas, chalés, bangalôs e hotéis independentes de 5 a 30 UHs com
gestão familiar ou enxuta, o problema da gestão fragmentada entre planilha, caderno, WhatsApp
e sistemas isolados ocorre e, se oferecermos um sistema único de reserva, hóspede, consumo e
caixa, então o retrabalho de digitação e os erros de reconciliação (overbooking, consumo não
cobrado, caixa que não bate) diminuem.

**Por que é arriscada:** se o dono não reconhece essa fragmentação como dor relevante — só
como "jeito de sempre foi" —, não há problema a vender e o negócio inteiro perde sentido.

**Critério de validação:** pelo menos 5 das 7+ operações entrevistadas relatam
espontaneamente, sem que o entrevistador cite o tema, pelo menos um episódio concreto dos
últimos 90 dias de erro causado por informação espalhada (overbooking, cobrança esquecida,
caixa não batendo).

**Critério de refutação:** 4 ou mais das 7+ operações não relatam nenhum episódio espontâneo
nos últimos 90 dias, ou tratam o tema como irrelevante quando provocadas.

**Evidência que buscamos:** episódio datado e nomeado (que erro, quando, o que aconteceu
depois), planilha/caderno mostrado na tela ou na entrevista, valor de reserva ou consumo
perdido citado pelo entrevistado. Não conta: "isso seria um problema", "acho que outros
sofrem com isso", elogio genérico ao sistema descrito.

**Fonte do teste:** perguntas do roteiro sobre rotina de reserva/consumo/caixa e sobre o
último erro operacional lembrado (tema H1 em `05-preparacao-entrevistas.md`).

**Status atual:** não testada — evidência ainda não coletada.

## H2 — Disposição a pagar

**Enunciado:** Para donos e gestores de pousadas, chalés, bangalôs e hotéis independentes de
5 a 30 UHs, o problema de não ter orçamento formal para sistema de gestão ocorre e, se
oferecermos um produto com o valor de mercado do porte (hipótese-âncora do grupo: R$
12.000/ano), então a taxa de intenção de compra declarada com preço apresentado aumenta.

**Por que é arriscada:** se o valor que o dono aceita pagar for muito abaixo do preço-âncora,
o modelo de receita do Lean Canvas v1 não se sustenta e precisa ser refeito antes de qualquer
investimento em vendas.

**Critério de validação:** pelo menos 4 das 7+ operações relatam gasto real (passado, já
pago) com PMS, planilha paga, consultor ou ferramenta de gestão em valor igual ou superior a
50% do preço-âncora anualizado.

**Critério de refutação:** 5 ou mais das 7+ operações nunca pagaram por nenhuma ferramenta de
gestão, ou pagam menos de 20% do preço-âncora anualizado.

**Evidência que buscamos:** valor efetivamente pago no passado, nome do fornecedor pago,
comprovante ou fatura citada. Não conta: "pagaria se tivesse orçamento", "acho um preço
justo", intenção futura sem histórico de pagamento.

**Fonte do teste:** perguntas do roteiro sobre gasto histórico com ferramentas/sistemas de
gestão (tema H2 em `05-preparacao-entrevistas.md`).

**Status atual:** não testada — evidência ainda não coletada.

## H3 — Quem decide é o dono, e ele decide sem TI

**Enunciado:** Para pousadas, chalés, bangalôs e hotéis independentes de 5 a 30 UHs, o
problema de não ter processo formal de compra de tecnologia ocorre e, se o canal de venda for
direto ao proprietário/gestor (sem depender de departamento de TI ou licitação), então o ciclo
de decisão de compra se mantém curto.

**Por que é arriscada:** se a decisão depender de terceiros (contador, matriz, sócio ausente)
ou de processo formal, o canal de venda direto ao dono falha e o ciclo de venda estimado fica
subdimensionado.

**Critério de validação:** pelo menos 5 das 7+ operações confirmam que a última compra de
sistema/ferramenta paga foi decidida por uma única pessoa (dono ou gestor), sem aprovação de
terceiro formal, em prazo de até 30 dias entre conhecer e contratar.

**Critério de refutação:** 4 ou mais das 7+ operações relatam decisão colegiada, aprovação
externa obrigatória ou ciclo de decisão acima de 90 dias.

**Evidência que buscamos:** relato de quem assinou/pagou a última ferramenta contratada,
tempo real entre conhecer e contratar. Não conta: "eu decidiria rápido", suposição sobre como
decidiriam uma compra hipotética.

**Fonte do teste:** perguntas do roteiro sobre a última decisão de compra de sistema/serviço
pago (tema H3 em `05-preparacao-entrevistas.md`).

**Status atual:** não testada — evidência ainda não coletada.

## H4 — Custo de troca superável

**Enunciado:** Para pousadas, chalés, bangalôs e hotéis independentes de 5 a 30 UHs
atualmente operando com planilha, caderno ou PMS, o problema do custo de migração (retrabalho
de troca, treinamento de equipe) ocorre e, se oferecermos migração assistida dos dados
existentes, então a taxa de abandono da ferramenta atual em favor do sistema novo aumenta.

**Por que é arriscada:** se o custo de troca percebido for maior que o incômodo atual, o
produto pode ser reconhecido como melhor e mesmo assim não ser adotado — matando a adoção
mesmo com H1 e H2 validadas.

**Critério de validação:** pelo menos 4 das 7+ operações relatam já ter trocado de
ferramenta/sistema de gestão pelo menos uma vez nos últimos 3 anos, sem trauma relatado que
impeça repetir a troca.

**Critério de refutação:** 4 ou mais das 7+ operações relatam nunca ter trocado de ferramenta
por medo de perder dado/histórico, ou relatam uma troca fracassada como motivo para não tentar
de novo.

**Evidência que buscamos:** episódio real de troca de sistema já feito (o quê, quando, como
foi), fornecedor anterior nomeado. Não conta: "trocaria se fosse fácil", intenção futura sem
histórico de troca real.

**Fonte do teste:** perguntas do roteiro sobre histórico de troca de ferramenta e o que
motivou ou impediu (tema H4 em `05-preparacao-entrevistas.md`).

**Status atual:** não testada — evidência ainda não coletada.

## H5 — Valor mensurável na receita

**Enunciado:** Para donos e gestores de pousadas, chalés, bangalôs e hotéis independentes de
5 a 30 UHs, o problema de decidir preço de diária sem dado de ocupação/ADR/RevPAR ocorre e, se
oferecermos visão 360° com essas métricas calculadas automaticamente, então a diária média
percebida pelo dono melhora (hipótese do grupo: +5% a 15%, a confirmar).

**Por que é arriscada:** se o dono não usa nem valoriza métrica de ocupação/ADR/RevPAR para
decidir preço, o diferencial central de valor do produto perde força de venda mesmo que o
problema de fragmentação (H1) seja real.

**Critério de validação:** pelo menos 4 das 7+ operações relatam já ter mudado preço de
diária com base em alguma leitura de ocupação ou desempenho passado (mesmo que informal), e
reconhecem que uma métrica automática ajudaria a decidir mais rápido ou com mais confiança.

**Critério de refutação:** 5 ou mais das 7+ operações decidem preço só por sazonalidade
percebida ou concorrência, sem nenhuma referência a ocupação/desempenho próprio, e não veem
valor em ter essa métrica calculada.

**Evidência que buscamos:** relato de decisão de preço passada com o raciocínio usado, ajuste
de preço datado. Não conta: "seria útil ver isso", elogio à ideia de métrica automática sem
exemplo de uso passado.

**Fonte do teste:** perguntas do roteiro sobre a última decisão de ajuste de preço e como foi
tomada (tema H5 em `05-preparacao-entrevistas.md`).

**Status atual:** não testada — evidência ainda não coletada.

## Hipóteses de segunda onda

- Precificação dinâmica como módulo pago à parte, além do plano base.
- Operação offline resiliente a conectividade instável, com sincronização posterior.
- Integração com OTA/channel manager para sincronizar disponibilidade e preço automaticamente.
- Leitura de nota fiscal por IA de visão como diferencial de venda (feature já existe, falta
  validar se pesa na decisão de compra).
- Módulo de restaurante além de comandas de serviço avulso.
- Expansão para operação multi-propriedade (rede de pousadas sob a mesma gestão).

## Gate de decisão

Após as 7+ entrevistas do CP2, o grupo decide com base no resultado agregado:

- **H1 refutada** ⇒ pivot de segmento ou de problema antes de qualquer linha de código nova —
  não adianta melhorar a solução se a dor não é a dor certa.
- **H1 validada e H2 refutada** ⇒ manter o segmento e o problema, revisar modelo de receita
  (preço, plano ou forma de cobrança) antes de investir em vendas.
- **H1 e H2 validadas, H3 refutada** ⇒ redesenhar canal de venda (ex.: passar por
  contador/consultor como influenciador, em vez de venda direta ao dono).
- **H1, H2 e H3 validadas, H4 refutada** ⇒ investir em migração assistida e redução de
  fricção de troca antes de escalar aquisição.
- **Todas validadas exceto H5** ⇒ manter a venda apoiada em fragmentação/organização (H1) e
  tratar ganho de receita (H5) como upsell a provar depois, não como argumento principal de
  venda.
- **Todas validadas** ⇒ perseverar no MVP como está, avançar para plano de aquisição e piloto
  pago fora da operação-âncora.

## Checklist do professor

- [x] Top 5 hipóteses ranqueadas por risco — seção "Backlog priorizado" e ordem H1→H5
- [x] Formato "Para [segmento], o problema [X] ocorre e, se oferecermos [Y], então [métrica Z] melhora" — campo "Enunciado" de cada hipótese
- [x] Critério de validação/refutação para cada uma — campos "Critério de validação" e "Critério de refutação" de H1 a H5
- [x] Foco em leap-of-faith assumptions — seção "Como priorizamos" e H1 identificada como leap-of-faith
