# Lean Canvas consolidado

Fonte única do canvas (o PDF lê esta tabela). Status: **VALIDADO** = fato técnico verificável; **SUSTENTADA** = persona coerente com dado público citado; **PARCIAL** = parte com evidência, o que falta está no status; **HIPÓTESE** = sem evidência. Persona é arquétipo construído sobre dados públicos e sobre o MVP: ela mostra onde a hipótese tende a falhar, não mede comportamento de morador. Personas em `validacao/personas.md`; fontes em `validacao/evidencias-publicas.md`.

| Bloco | Resumo (grade do PDF) | Detalhe | Status | Evidência ou hipótese a validar |
| --- | --- | --- | --- | --- |
| 1. Problema | O morador vê o bairro todo como seguro ou perigoso, sem granularidade nem confiança no dado. BO sofre subnotificação. | Segurança lidera as preocupações do brasileiro. Dado oficial (BO) é por bairro e incompleto. Relato avulso de vizinho não tem como ser checado. | SUSTENTADA (persona + dado público: FBSP/Datafolha 2026, IBGE PNAD 2021, Ipsos out/2026) | Ipsos out/2026: crime e violência em 1º (46%). FBSP/Datafolha 2026: 56,8% das mulheres temem andar pela vizinhança à noite. IBGE 2021: só 44,8% dos furtos fora de casa vão à polícia. Pipeline: cerca de 20% dos BOs da capital sem localização. H1 (informação por trecho): as 3 personas confirmam. |
| 2. Segmentos de cliente | Moradores urbanos (SP no MVP); condomínios e empresas; prefeitura e guarda municipal. | Early adopter provável: quem cuida de alguém (filho, mãe) e se preocupa com o trajeto. Prefeitura e condomínio são pagantes planejados, fora do MVP. | PARCIAL (cuidador e síndico coerentes; falta dado de pagamento e de prefeitura) | H2 parcial: o usuário recorrente é quem cuida de alguém (Célia, Ana). H3 parcial: o síndico (Marcos) paga só após piloto gratuito e assembleia. H4: sem evidência pública nem persona. |
| 3. Proposta de valor única | Atenção por hexágono (~170 m), não por bairro; relato só vale depois de outro morador confirmar. | Cuidar de quem é seu, sem vocabulário de medo ("atenção", nunca "perigo"). Posição de membro do círculo só é vista com consentimento e expira em 2 min. | PARCIAL (persona entende hexágono e confia no confirmado; falta teste com morador real) | Entregue no MVP. H5: as 3 personas entendem o hexágono, pedem o nível em texto (já existe) e confiam mais no relato confirmado; falta teste de compreensão com morador real. |
| 4. Solução | App web mobile: mapa de calor H3, relato e confirmação de ponto, círculo de proteção, cadastro da casa por foto do comprovante, resumo por IA do hexágono. | MVP em produção no Azure desde 11/11/2026, dados da SSP-SP pelo pipeline (gold). Painel para prefeitura e plano em grupo não existem ainda. | VALIDADO (MVP em produção, fato técnico) | Evidência técnica: MVP em URL pública e fluxo central funcionando (README, `Entregaveis/DevOps`). Validação de uso por morador: ver H1 a H6. |
| 5. Canais | Associações de bairro e grupos de moradores; condomínios por síndico; prefeitura por licitação ou piloto. | App web aberto por link, sem loja no começo. O boca a boca entre vizinhos vira o canal do relato confirmado. | PARCIAL (grupos de bairro crescem por indicação: Mooca 2019; falta aceite de associação) | H6 parcial: o grupo da Mooca (2019) cresceu por indicação e o síndico aponta o Conseg; falta aceite de associação. Canal de licitação é lento e depende de processo público. |
| 6. Fontes de receita | Licença à prefeitura; assinatura por unidade em condomínio; premium para o cidadão (freemium). | Preços indicativos e a conta em `modelo-de-negocio.md`. Nenhuma receita existe hoje. | HIPÓTESE (sem dado público de pagamento; persona só indica onde o preço falha) | H7: Célia aceita ~R$ 10; Ana, estudante, só até R$ 5 (refuta o preço para esse perfil). H3 e H4 acima. Preços são premissas, não pesquisa de mercado. |
| 7. Estrutura de custos | Infra Azure real de US$ 12,41/mês; banco, IA e moderação em premissa. | Custo medido: App Service B1 (relatório DevOps). Premissas: banco pago, chamadas de LLM, horas de moderação. | PARCIAL (infra medida; banco, IA e moderação em premissa) | Evidência: US$ 12,41/mês (portal Azure, 11/11/2026). Premissas explícitas em `modelo-de-negocio.md`. |
| 8. Métricas-chave | Hexágonos ativos; relatos confirmados por semana; tempo médio de confirmação; contratos institucionais. | Fórmulas, fonte e baseline em `indicadores.md`. | PARCIAL (baseline de cobertura real; uso a medir) | Baseline de cobertura vem da camada gold (10.100 hexágonos). Uso real: a medir. |
| 9. Vantagem competitiva | Camada de confiança por confirmação sobre dado oficial, na grade H3, com pipeline próprio. | Quanto mais moradores confirmando, mais difícil de copiar. Com zero usuários reais, hoje a vantagem é técnica (pipeline + produto no ar), não de rede. | PARCIAL (precedente de crescimento por vizinhança; efeito de rede não testado) | H8 parcial: precedente do grupo da Mooca (1 mil moradores em 20 grupos); Marcos diz que só entra quem vê vizinho entrando. Sem teste do Zonari. |

# O que mudou pelo caminho

Os checkpoints da disciplina foram feitos sobre outra ideia, a Yamanashi: sistema de gestão (reservas, CRM, financeiro) para pousadas e hotéis independentes de 5 a 30 UHs, em grupo de 5 integrantes (`CPs/CP1/`, `CPs/CP2/`). A GS é outra startup, o Zonari (segurança de bairro), feita pelo autor sozinho [DECIDIDO 2026-11-14]. Os dados da Yamanashi não valem para o Zonari: nenhuma hipótese, número ou entrevista de lá sustenta um bloco deste canvas, e por isso os Status acima não mudaram. O que atravessou foi o método e alguns aprendizados, listados abaixo com o arquivo de origem.

**CP1 (23/08/2026, refeito em 16/09/2026): descoberta do problema, tudo hipótese.**

- Canvas v1 genérico ("hub de serviços", "pequeno e médio porte") virou v2 com problema em 3 dores, segmento com fronteira (5 a 30 UHs) e escopo negativo do MVP (`CP1/01-lean-canvas.md`, "Mudanças em relação ao v1").
- Números herdados sem fonte (licença de R$ 12.000/ano, burn de R$ 9.500) passaram a vir rotulados como hipótese não validada; métricas de vaidade foram trocadas por valor, ativação e decisão.
- Backlog H1 a H5 com critério de confirmação e de refutação fixado antes de entrevistar (`CP1/04-backlog-hipoteses.md`). Nenhuma entrevista existia ainda (`CP1/README.md`).

**CP2 (06/09/2026, refeito em 17/09/2026): validação, decisão "iterar".**

- 7 entrevistas em role-play, declaradas simuladas e não de campo (`CP2/01-entrevistas-fichas.md`, "Nota de método"). Resultado: dor confirmada (H1), dono decide sozinho (H3), preço de R$ 12.000/ano refutado (H2: 5 de 7 pagavam menos de 20% ou nada), valor em número de ocupação refutado (H5) (`CP2/02-entrevistas-consolidacao.md`).
- O que mudou: licença anual virou mensalidade escalada por porte (hipótese R$ 8 a 15 por UH, não validada); dashboard virou "número pronto na decisão"; migração e adesão da equipe entraram no escopo da oferta (`CP2/03-value-proposition.md`, `CP2/04-variacoes-posicionamento.md`).

**CP2 para a GS: o que se manteve no Zonari (método, não evidência).**

- Persona-arquétipo com 8 perguntas, hipóteses H1 a H8 e status por bloco: a mesma regra de separar fato, evidência pública e hipótese. Aqui também não há entrevista de campo; o canvas diz isso em vez de contar persona como validação.
- Preço: o CP2 mostrou disposição a pagar abaixo da âncora; no Zonari o preço é premissa declarada, o estudante não paga (Ana) e o condomínio exige piloto gratuito antes de cobrar (Marcos).
- Adoção e migração como adversário: o Zonari reduz atrito com "Digitar o endereço" e com o cuidador fazendo o cadastro do idoso (lista abaixo).
- Valor entregue pronto: nível de atenção em texto e resumo por IA no lugar de tabela de crimes (bloco 3).
- O que a GS mudou de fato e não vem dos CPs: segmento (hospedagem para morador urbano), problema (fragmentação operacional para falta de informação por trecho), canal (indicação ao dono para grupos de bairro, síndico e prefeitura) e receita (licença anual para freemium, assinatura por unidade e licença municipal).

Mudanças verificáveis no repositório (Zonari):

- Nome fechado como Zonari (empresa e produto com a mesma marca).
- Painel da prefeitura e plano em grupo ficaram fora do MVP: o MVP entrega o lado do morador.
- Fonte oficial: o portal da SSP voltou ao ar em 14/11/2026 e a semente do mapa vem dos BOs reais, pelo pipeline de Dados.
- Relatos do pipeline são fictícios; relatos reais só existem pelo app.

Ajustes provocados pelas objeções das personas (`validacao/personas.md`):

- **Early adopter e premium:** Ana (estudante) não paga R$ 9,90; Célia (cuidadora) paga. O premium passa a mirar quem cuida de alguém; o estudante usa o plano gratuito. O preço de R$ 9,90 não mudou, só o alvo.
- **Condomínio:** Marcos só leva a proposta à assembleia depois de piloto gratuito de 60 dias e com número de moradores ativos; R$ 4 por unidade é teto, não ponto de partida. O canal do bloco 5 passa a ser piloto gratuito antes da cobrança.
- **Concorrência gratuita:** o Vizinhança Solidária da PM já existe; o Zonari não compete com o grupo, entrega por trecho com fonte oficial (posicionamento do bloco 3).
- **Privacidade:** Ana e Célia hesitam com a foto da conta de luz e com o rastreio de idoso. O app já oferece "Digitar o endereço", diz que a foto é lida e descartada, e a posição do círculo exige consentimento e expira em 2 minutos; o pitch deve mostrar isso.
- **Denúncia falsa:** Ana teme relatar assalto; o relato só conta depois da confirmação de outro morador (já no MVP). [PROPOSTO] mostrar a data do relato na lista de pontos, que hoje não aparece.
- **Atrito do idoso:** o cuidador faz o cadastro e o convite; quem é cuidado só usa o código e o interruptor de localização.
