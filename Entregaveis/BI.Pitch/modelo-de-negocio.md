# Modelo de negócio

Toda cifra abaixo é **premissa** do autor, salvo o custo de infra (medido). Nenhuma receita existe hoje e nenhum preço foi testado com cliente.

## Segmentos e o que cada um compra

| Segmento | O que compra | Dor que resolve | Preço indicativo (premissa) |
|---|---|---|---|
| Cidadão | Premium: círculo ampliado e alertas por horário | Medo de circular sem informação do entorno | Freemium; premium R$ 9,90 por mês |
| Condomínio e empresa | Plano em grupo para moradores ou funcionários | Falta de canal confiável sobre o entorno | R$ 4,00 por unidade por mês (100 unidades = R$ 400) |
| Prefeitura e guarda municipal | Painel de hexágonos com relatos confirmados | Não enxergar os pontos de atenção reais | R$ 3.000 por mês por região |

Entrada gratuita para o cidadão (ver mapa, relatar, confirmar). Canais: associação de bairro, síndico, piloto com prefeitura (canvas, bloco 5).

## Premissas

| Id | Premissa | Valor | Observação |
|---|---|---|---|
| P1 | Câmbio | US$ 1 = R$ 5,50 | Premissa de cálculo, não cotação do dia. |
| P2 | Taxa de loja ou pagamento sobre o premium | 15% | Líquido por assinante = 9,90 x 0,85 = R$ 8,415. |
| P3 | Preços | Tabela acima | Sem pesquisa de mercado; testar na validação. |
| P4 | Banco pago (Supabase Pro) | US$ 25 por mês | Preço público a confirmar; hoje o plano é gratuito. |
| P5 | Chamadas de LLM (OpenRouter) | R$ 100 por mês | Estimativa sem medição de uso real. |
| P6 | Moderação e suporte | R$ 400 por mês (20 h x R$ 20) | Hora do fundador valorada por premissa. |
| P7 | Conversão freemium para premium | 3% | Hipótese a validar. |

## Estrutura de custo mensal (operação mínima)

| Item | Conta | R$ por mês |
|---|---|---|
| Infra Azure (App Service B1) | US$ 12,41 x 5,50 (medido em US$, convertido por P1) | 68,26 |
| Banco (Supabase Pro) | US$ 25 x 5,50 (P4) | 137,50 |
| LLM | P5 | 100,00 |
| Moderação e suporte | P6 | 400,00 |
| **Total** | 68,26 + 137,50 + 100,00 + 400,00 | **705,76** |

Fora do total: alertas do Azure (US$ 0,10 por mês cada, relatório DevOps) e domínio próprio.

## A conta fecha?

| Cenário | Conta | Resultado |
|---|---|---|
| Só cidadão | 705,76 / 8,415 = 83,9, ou seja 84 assinantes premium. Com P7 (3%), 84 / 0,03 = 2.800 usuários ativos. | Fecha com 84 pagantes |
| Só condomínios | 705,76 / 400 = 1,76, ou seja 2 condomínios de 100 unidades (R$ 800). | Fecha com 2 contratos; sobra R$ 94,24 |
| Só prefeitura | 705,76 / 3.000 = 0,24, ou seja 1 região cobre o custo. | Fecha com 1 contrato, mas o ciclo de compra pública é longo: fora do cenário base |
| **Cenário base (sem prefeitura)** | 1 condomínio de 100 unidades (R$ 400,00) + 40 assinantes premium (40 x 8,415 = R$ 336,60) = R$ 736,60 | R$ 736,60 contra R$ 705,76: **fecha, sobra R$ 30,84** |

Leitura honesta: a conta fecha com poucos pagantes porque o custo é baixo. O risco não está no custo, está em haver quem pague: H3, H4 e H7 do canvas seguem sem validação.

## Escala

Custo cresce por degraus (plano de banco, instância maior). A premissa de operação mínima vale até o limite do plano B1; não foi feito teste de carga, então o ponto em que o custo salta é desconhecido.
