# Evidências públicas e internas por hipótese

Cada número abaixo foi lido na fonte citada (lista no fim, com link). Quando só consegui ler uma reportagem sobre a pesquisa, a fonte diz isso. Onde não achei número público, a célula diz "sem fonte" e a hipótese não é marcada como sustentada.

## Hipótese, evidência e o que ela sustenta

| Hipótese | Evidência (fonte, ano, número) | O que sustenta | Status |
|---|---|---|---|
| H1: o morador sente falta de informação por trecho, não por bairro | [F1] FBSP/Datafolha 2026: andar pela vizinhança depois de anoitecer dá medo a 47,6% dos brasileiros, 56,8% das mulheres. [F2] IBGE PNAD Contínua 2021: 63,6% das mulheres evitaram chegar ou sair muito tarde de casa. [I2] Seed do app: dentro do mesmo bairro há hexágonos baixos e elevados (Mooca 5 elevados e 9 baixos; Santana 5 e 9). | O medo é de caminhar à noite pela vizinhança, e o dado oficial muda de um hexágono para outro dentro do bairro. Personas confirmam o desejo por trecho. | SUSTENTADA |
| H2: existe quem use toda semana (círculo e trajeto) | [F2] 63,6% das mulheres mudam o horário de chegar ou sair. [F1] 56,8% das mulheres temem andar pela vizinhança depois de anoitecer. Sem fonte pública sobre uso semanal de app de segurança. | Há motivo recorrente (trajeto noturno), mas o uso semanal do app não tem dado. | PARCIAL |
| H3: condomínio paga plano em grupo | [F5] Grupo de WhatsApp de bairro na Mooca, 2019: cerca de 1 mil participantes em 20 grupos por quadrante. [F6] Vizinhança Solidária institucionalizada em lei estadual (2018) e municipal (2026). Sem fonte sobre pagamento por condomínio. | A demanda por canal organizado de vizinhos existe e é gratuita hoje; a disposição a pagar não tem dado. | PARCIAL |
| H4: prefeitura compra painel de hexágonos | Sem fonte pública sobre compra de painel de dados de segurança por prefeituras. [F6] Lei municipal de 2026 mostra interesse institucional em vizinhança organizada, não em compra. | Nada sustenta a compra. | HIPÓTESE |
| H5: o hexágono é compreensível e relato confirmado gera confiança | [F3] IBGE 2021: 23,6% de quem não procurou a polícia após furto disse que não acreditava na polícia; só 44,8% dos furtos fora de casa foram à polícia. [F5] Grupo da Mooca exige indicação e identificação do morador para entrar. | Há desconfiança do canal oficial e preferência por canal checado; a compreensão do hexágono não foi medida. | PARCIAL |
| H6: associação de bairro aceita divulgar | [F5] O grupo da Mooca cresceu por indicação, com 20 grupos e aproximação com Conseg, PM e bombeiros. Sem fonte sobre associação divulgar app. | Canal de boca a boca existe; aceite de associação não tem dado. | PARCIAL |
| H7: o morador paga pelo premium | Sem fonte pública sobre disposição a pagar por app de segurança. [F4] Ipsos 10/2026: crime e violência lideram as preocupações (46%), o que mostra preocupação, não pagamento. | Preocupação alta; preço R$ 9,90 segue premissa. | HIPÓTESE |
| H8: efeito de rede por densidade | [F5] Grupo da Mooca: de menos de 100 moradores de uma rua a cerca de 1 mil em 20 grupos por boca a boca, mas sob regra de indicação e moderação. | Precedente de crescimento por vizinhança; sem teste do Zonari. | PARCIAL |
| Problema do canvas: percepção de insegurança e subnotificação | [F4] Ipsos 10/2026: 46% citam crime e violência, 1º lugar. [F3] 44,8% dos furtos fora de casa vão à polícia. [I3] Cerca de 20% dos BOs da capital não têm localização e são descartados na camada raw do pipeline. | O dado oficial é incompleto e o morador está preocupado. | SUSTENTADA |

## Evidências internas (pipeline de Dados)

- **[I1]** `gold.atencao_hexagono`: 10.100 hexágonos H3 res 9. Em 2026-T3: 951 elevados (9,4%), 3.643 moderados e 5.506 baixos. Fonte: `Entregaveis/Dados/evidencias/consulta_camadas.txt`.
- **[I2]** Seed do app (`app/backend/seed/hexagonos.csv`, 9.297 hexágonos, SSP real, janela de 12 meses até 2026-09-30): variação de nível dentro do bairro, por exemplo Mooca (83 hexágonos: 18 elevados, 47 moderados, 18 baixos), Santana (109: 19, 65 e 25), Santo Amaro (139: 34, 60 e 45), Capão Redondo (136: 20, 104 e 12).
- **[I3]** 1.833.922 BOs na bronze (2022 a 2026). Na capital em 2022 foram 486.864 BOs e 100.851 (cerca de 20,7%) vieram sem localização e foram descartados na raw. Fonte: mesmo arquivo de [I1].
- Limite: os 150 relatos do pipeline são fictícios; o app só tem relatos reais pelo uso.

## Fontes

- [F1 FBSP/Datafolha, Medo do Crime e Eleições 2026 (reportagem Alma Preta, 11/05/2026)](https://almapreta.com.br/sessao/cotidiano/datafolha-forum-medo-violencia/)
- [F2 IBGE, PNAD Contínua, módulo Sensação de segurança 2021 (reportagem O Povo, 08/12/2022)](https://mais.opovo.com.br/jornal/cidades/2022/12/08/mulheres-pretos-e-pardos-temem-mais-ser-vitimas-de-violencias.html)
- [F3 IBGE, PNAD Contínua, Vitimização: Furtos e roubos 2021 (agência IBGE)](https://agenciadenoticias.ibge.gov.br/agencia-noticias/2012-agencia-de-noticias/noticias/35759-em-2021-4-0-dos-domicilios-do-pais-tinham-pelo-menos-uma-vitima-de-furto)
- [F4 Ipsos, What Worries the World, outubro de 2026 (Times Brasil)](https://timesbrasil.com.br/brasil/corrupcao-passa-a-ser-a-segunda-maior-preocupacao-dos-brasileiros-diz-ipsos/)
- [F5 Grupo de WhatsApp de moradores da Mooca, SP (Estadão Conteúdo, 24/04/2019)](https://www.tribunapr.com.br/noticias/brasil/em-sp-grupo-usa-aplicativo-para-fazer-rondas-na-mooca/)
- [F6 Alesp, Lei 16.771/2018 (Vizinhança Solidária)](https://www.al.sp.gov.br/repositorio/legislacao/lei/2018/lei-16771-18.06.2018.html)
- [F6 Câmara Municipal de São Paulo, Lei 18.383/2026 (Vizinhança Solidária)](https://www.saopaulo.sp.leg.br/iah/fulltext/leis/L18383.pdf)

Limites: [F1] e [F2] foram lidos em reportagens sobre as pesquisas, não nos relatórios originais. [F3] vem do texto da agência IBGE transcrito em resultado de busca; o número 44,8% e os 23,6% e 24,1% aparecem ali. As leis de [F6] constam apenas na lista de resultados da busca; o conteúdo do texto da lei não foi lido, por isso só afirmo que existem.
