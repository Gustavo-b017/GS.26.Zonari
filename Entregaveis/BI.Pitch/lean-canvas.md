# Lean Canvas consolidado

Fonte única do canvas (o PDF lê esta tabela). Status: **VALIDADO** = há evidência verificável citada; **PARCIAL** = parte com evidência, parte hipótese; **HIPÓTESE** = a validar com morador real (kit em `validacao/`). Hoje nenhuma entrevista com morador foi feita: tudo que depende do comportamento do morador é hipótese.

| Bloco | Resumo (grade do PDF) | Detalhe | Status | Evidência ou hipótese a validar |
|---|---|---|---|---|
| 1. Problema | O morador vê o bairro todo como seguro ou perigoso, sem granularidade nem confiança no dado. BO sofre subnotificação. | Segurança lidera as preocupações do brasileiro. Dado oficial (BO) é por bairro e incompleto. Relato avulso de vizinho não tem como ser checado. | PARCIAL | Evidência (fonte secundária, citada em `docs/canvas/plano-do-produto.md`): crime e violência em 1º lugar no Ipsos de outubro/2026 (46%); subnotificação de BO (Sou da Paz). Hipótese H1: o morador sente falta de informação por trecho, não por bairro. |
| 2. Segmentos de cliente | Moradores urbanos (SP no MVP); condomínios e empresas; prefeitura e guarda municipal. | Early adopter provável: quem cuida de alguém (filho, mãe) e se preocupa com o trajeto. Prefeitura e condomínio são pagantes planejados, fora do MVP. | HIPÓTESE | H2: existe um morador que usaria isso toda semana. H3: condomínio paga por plano em grupo. H4: prefeitura compra painel de hexágonos. |
| 3. Proposta de valor única | Atenção por hexágono (~170 m), não por bairro; relato só vale depois de outro morador confirmar. | Cuidar de quem é seu, sem vocabulário de medo ("atenção", nunca "perigo"). Posição de membro do círculo só é vista com consentimento e expira em 2 min. | HIPÓTESE | Entregue no MVP, mas o valor percebido não foi medido. H5: o morador entende o hexágono e confia mais num relato confirmado. |
| 4. Solução | App web mobile: mapa de calor H3, relato e confirmação de ponto, círculo de proteção, cadastro da casa por foto do comprovante, resumo por IA do hexágono. | MVP em produção no Azure desde 11/11/2026, dados da SSP-SP pelo pipeline (gold). Painel para prefeitura e plano em grupo não existem ainda. | VALIDADO | Evidência técnica: MVP em URL pública e fluxo central funcionando (README, `Entregaveis/DevOps`). Validação de uso por morador: ver H1 a H6. |
| 5. Canais | Associações de bairro e grupos de moradores; condomínios por síndico; prefeitura por licitação ou piloto. | App web aberto por link, sem loja no começo. O boca a boca entre vizinhos vira o canal do relato confirmado. | HIPÓTESE | H6: associação de bairro aceita divulgar. Canal de licitação é lento e depende de processo público. |
| 6. Fontes de receita | Licença à prefeitura; assinatura por unidade em condomínio; premium para o cidadão (freemium). | Preços indicativos e a conta em `modelo-de-negocio.md`. Nenhuma receita existe hoje. | HIPÓTESE | H7: o morador paga pelo premium; H3 e H4 acima. Preços são premissas, não pesquisa de mercado. |
| 7. Estrutura de custos | Infra Azure real de US$ 12,41/mês; banco, IA e moderação em premissa. | Custo medido: App Service B1 (relatório DevOps). Premissas: banco pago, chamadas de LLM, horas de moderação. | PARCIAL | Evidência: US$ 12,41/mês (portal Azure, 11/11/2026). Premissas explícitas em `modelo-de-negocio.md`. |
| 8. Métricas-chave | Hexágonos ativos; relatos confirmados por semana; tempo médio de confirmação; contratos institucionais. | Fórmulas, fonte e baseline em `indicadores.md`. | PARCIAL | Baseline de cobertura vem da camada gold (10.100 hexágonos). Uso real: a medir. |
| 9. Vantagem competitiva | Camada de confiança por confirmação sobre dado oficial, na grade H3, com pipeline próprio. | Quanto mais moradores confirmando, mais difícil de copiar. Com zero usuários reais, hoje a vantagem é técnica (pipeline + produto no ar), não de rede. | HIPÓTESE | H8: o efeito de rede aparece com densidade de moradores por região; não testado. |

# O que mudou pelo caminho

Mudanças verificáveis no repositório (o histórico de checkpoints CP1 e CP2 da disciplina não está no repo):

- Nome fechado como Zonari (empresa e produto com a mesma marca).
- Painel da prefeitura e plano em grupo ficaram fora do MVP: o MVP entrega o lado do morador.
- Fonte oficial: o portal da SSP estava fora do ar, então a semente do mapa vem da amostra do pipeline de Dados.
- Relatos do pipeline são fictícios; relatos reais só existem pelo app.

PENDENTE: o grupo informar as hipóteses validadas nos CP1 e CP2 e o que mudou por causa delas (a rubrica pede isso; o repositório não guarda esse histórico).
