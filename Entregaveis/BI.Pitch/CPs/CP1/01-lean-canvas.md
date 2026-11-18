# Lean Canvas v2 — Yamanashi

> **CP1 — Lean Canvas** · Startup Yamanashi · Turma 4ESPR · Entrega 23/08/2026 (refeita em 16/09/2026)

Versão 2 do canvas do grupo. Evolui a v1 (entregue no CP1 original) com rotulagem explícita de
hipótese vs. fato, e com evidência de produto real vinda de um piloto em operação (sem nomear o
cliente — ver seção "Vantagem Injusta"). Hipótese mais arriscada do conjunto: **H1 — dor de
fragmentação** (ver Backlog de Hipóteses, item 4 do CP1).

## Canvas em uma página

| # Bloco | Conteúdo |
|---|---|
| 1. Problema | Gestão de pousadas/hotéis independentes (5–30 UHs) fragmentada entre planilha, caderno, WhatsApp e sistemas isolados: overbooking, retrabalho financeiro e perda de histórico do hóspede. Hoje resolvem com Excel, PMS genérico ou "no olho". |
| 2. Segmentos de Clientes | Donos e gestores de pousadas/chalés/bangalôs/hotéis independentes de 5–30 UHs em destinos de natureza/interior, gestão familiar ou enxuta. Early adopter: nosso piloto, uma hospedagem boutique no interior do TO. |
| 3. Proposta de Valor Única | Sistema único que substitui planilha + WhatsApp + PMS solto por operação, financeiro e jurídico de hospedagem num só lugar, com segurança de dados que planilha não tem. Pitch: "O sistema que sua pousada teria se contratasse um time de engenharia — sem contratar um time de engenharia." |
| 4. Solução | (a) Reservas sem overbooking com preço calculado no servidor; (b) CRM de hóspede com assinatura eletrônica de termo com validade jurídica; (c) dashboard com ocupação/ADR/RevPAR e financeiro com DRE. Fora do MVP: integração com OTA (Booking/Airbnb), app mobile nativo, multi-idioma. |
| 5. Canais | Teste imediato: indicação direta a donos de pousada via rede do fundador + WhatsApp. Escala futura (hipótese, não testada): parceria com contador/consultor de hotelaria e associações do setor. |
| 6. Fontes de Receita | Licença anual de software por propriedade. Hipótese de preço (herdada da v1, não validada): ~R$ 12.000/ano — a confirmar em entrevista (H2). |
| 7. Estrutura de Custos | Fixos: hospedagem cloud/infra (hipótese: ~US$ 30/mês), domínio, ferramentas de dev. Variáveis: IA de leitura de nota fiscal por uso, suporte ao cliente. Burn mensal estimado (hipótese, herdada da v1): ~R$ 9.500 combinando infra + dedicação do time — a validar com custo real de operação. |
| 8. Métricas-Chave | Valor: retenção de propriedades pagantes mês a mês. Ativação: 1ª reserva lançada + 1º termo assinado eletronicamente na plataforma. Decisão (go/no-go): taxa de conversão de demo em piloto pago — sem essa métrica, não sabemos se o problema é urgente o bastante para pagar. |
| 9. Vantagem Injusta | Hoje: produto já existe e roda em operação real (não é mockup) — reservas sem overbooking, assinatura eletrônica com cadeia de prova, dashboard com KPIs de hotelaria calculados no banco, importação de nota fiscal por IA de visão, estoque em ledger imutável. A construir: dados de múltiplos clientes para benchmarking setorial e efeito de rede via indicação entre pousadas. |

## 1. Problema

**Top 3 dores:**
1. Overbooking e erro de preço por controle manual em planilha/caderno — sem trava automática de sobreposição de datas.
2. Perda de histórico e de rastreabilidade do hóspede (CPF, consentimento, preferências) espalhada entre WhatsApp, papel e memória da equipe.
3. Falta de visão financeira e de ocupação em tempo real — dono descobre problema de caixa ou de baixa ocupação tarde demais.

**Como resolvem hoje (alternativas):** planilha Excel/Google Sheets, caderno físico na recepção, WhatsApp para reservas e comunicação com hóspede, PMS genérico não especializado em operação pequena, ou nenhuma ferramenta além da memória do gestor.

## 2. Segmentos de Clientes

**Quem tem a dor:** proprietários e gestores de pousadas, chalés, bangalôs e hotéis independentes de 5 a 30 UHs, em destinos de natureza/interior, com gestão familiar ou equipe enxuta (sem TI dedicado).

**Early adopters:** nosso piloto — hospedagem boutique no interior do Tocantins, já operando o produto em produção. Próximos early adopters (hipótese): pousadas indicadas pela rede do fundador, mesmo porte e perfil de gestão.

## 3. Proposta de Valor Única

**Por que você, em 1 frase:** substituímos planilha, WhatsApp e PMS solto por um sistema único que já nasce com segurança jurídica (assinatura eletrônica de termo) e visão de dados (ocupação, ADR, RevPAR) que pousada pequena normalmente não tem acesso.

**High-concept pitch:** "O sistema que sua pousada teria se contratasse um time de engenharia — sem contratar um time de engenharia."

## 4. Solução

**Top 3 funcionalidades do MVP:**
1. Reservas com calendário, preço progressivo e trava de overbooking no banco de dados (constraint de intervalo sem sobreposição) — preço nunca decidido pelo cliente.
2. CRM de hóspede com assinatura eletrônica de termo/consentimento (token de 256 bits, hash SHA-256, IP, timestamp de servidor) — dispensa papel e reduz risco jurídico do dono.
3. Dashboard com KPIs de hotelaria (ocupação, ADR, RevPAR, ticket médio) e financeiro básico (DRE, fluxo de caixa) liberado por papel de acesso.

**Fora do MVP (explicitamente):** integração automática com OTAs (Booking.com, Airbnb), aplicativo mobile nativo, consulta automática à SEFAZ na importação de nota, multi-idioma, segundo fator de autenticação na assinatura eletrônica.

## 5. Canais

**Teste imediato (1 canal por vez):** indicação pessoal do fundador a donos de pousada da região + contato direto via WhatsApp, ancorado no piloto já em produção como prova social.

**Escala futura (hipótese, ainda não testada):** parceria com contadores/consultores de hotelaria que atendem múltiplas pousadas, e associações/sindicatos do setor de turismo regional.

## 6. Fontes de Receita

**Modelo:** licença de uso do software cobrada por propriedade, recorrência anual.

**Hipótese de preço** (herdada da v1 do grupo, não validada): ~R$ 12.000/ano por propriedade — a confirmar nas entrevistas (hipótese H2 do Backlog).

## 7. Estrutura de Custos

**Fixos:** infraestrutura cloud/banco de dados (hipótese: ~US$ 30/mês), domínio, ferramentas de desenvolvimento e monitoramento.

**Variáveis:** custo de chamada de IA de visão para leitura de nota fiscal por documento processado, suporte a cliente conforme base cresce.

**Burn mensal estimado (hipótese, herdada da v1):** ~R$ 9.500, somando infraestrutura e valor de mercado do tempo do time dedicado — ainda não medido com dado real de operação, tratar como hipótese a validar.

## 8. Métricas-Chave

**Métrica de valor (retenção real, não vaidade):** % de propriedades pagantes que renovam a licença de um período para o outro.

**Métrica de ativação:** propriedade que lança a 1ª reserva e obtém a 1ª assinatura eletrônica de termo dentro dos primeiros 30 dias de uso.

**Métrica de decisão (go/no-go do negócio):** taxa de conversão de demonstração para piloto pago — se baixa, sinaliza que H2 (disposição a pagar) é falsa.

## 9. Vantagem Injusta

**Vantagem hoje:** o produto não é protótipo — está em produção numa operação real, com reservas sem overbooking garantido por constraint de banco, assinatura eletrônica com cadeia de prova jurídica (token, hash, IP, timestamp), dashboard com KPIs de hotelaria calculados no servidor, importação de nota fiscal por foto lida por IA de visão, e estoque em modelo de razão imutável. Isso é evidência de execução técnica difícil de replicar rápido por um concorrente que começa do zero.

**Vantagem a construir:** base comparativa de ocupação/ADR entre múltiplas propriedades (benchmarking setorial) e efeito de rede via indicação entre pousadas da mesma região — nenhuma das duas existe ainda, dependem de mais clientes.

## Destaques exigidos

> **Problema:** gestão de pousadas/hotéis independentes de 5–30 UHs fragmentada entre planilha, caderno, WhatsApp e sistemas isolados — gera overbooking, retrabalho financeiro e perda de histórico do hóspede.

> **Segmento:** donos e gestores de pousadas/chalés/bangalôs/hotéis independentes de 5–30 UHs, destinos de natureza/interior, gestão familiar ou enxuta.

> **Proposta de Valor Única:** sistema único que substitui planilha + WhatsApp + PMS solto por operação, financeiro e jurídico de hospedagem num só lugar, com segurança de dados que planilha não oferece.

## Mudanças em relação ao v1

| Bloco | O que mudou | Por quê |
|---|---|---|
| Problema | De "organização de espaços" genérico para 3 dores específicas e nomeadas (overbooking, perda de histórico, falta de visão financeira). | Precisão de escopo — v1 era amplo demais para gerar pergunta de entrevista testável. |
| Segmento | Faixa de UHs definida (5–30) e perfil de gestão (familiar/enxuta) explicitados; early adopter nomeado (o piloto, anonimizado). | v1 dizia "pequeno e médio porte" sem fronteira operacional; agora dá para identificar quem entrevistar. |
| Proposta de Valor Única | De "Hub de serviços" genérico para 1 frase comparativa direta com a alternativa real do cliente (planilha/WhatsApp/PMS solto). | O template exige diferenciação clara, não lista de funcionalidades. |
| Solução | Top 3 funcionalidades do MVP explicitadas e escopo negativo (fora do MVP) adicionado pela primeira vez. | v1 listava 7 funcionalidades sem hierarquia; sem corte de escopo o MVP não é MVP. |
| Canais | Separado canal de teste imediato de canal de escala futura. | v1 misturava site, WhatsApp e e-mail sem sequência de teste. |
| Métricas-Chave | Substituídas métricas de vaidade (economia de 50%) por métrica de valor, ativação e decisão. | Instrução do professor: "sem vaidade" — v1 media resultado hipotético, não comportamento. |
| Vantagem Injusta | De "unificação do sistema" abstrato para evidência concreta de produto em produção (sem nomear cliente). | Ganho real de evidência: agora há piloto rodando, não só intenção. |
| Receita / Custos | Números da v1 mantidos, mas agora rotulados explicitamente como hipótese não validada. | Rigor metodológico exigido pela disciplina — número sem validação não é fato. |

A maior parte das mudanças é ganho de precisão e rotulagem de hipótese; ainda não há evidência de entrevista formal — isso é o objetivo dos itens 4 e 5 deste CP1.

## Checklist do professor

- [x] Canvas completo com os 9 blocos preenchidos — seções 1 a 9 acima.
- [x] Problema, segmento e proposta única de valor em destaque — seção "Destaques exigidos".
- [x] Versão 1 — vai evoluir a cada entrega — este é o v2; seção "Mudanças em relação ao v1" documenta a evolução e o motivo de cada mudança.
