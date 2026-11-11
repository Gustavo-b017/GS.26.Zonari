# GS CitizenTech — Plano do Produto

- **Fonte:** https://claude.ai/artifact/9ina7amZkhoRvXBrBxi8kY
- **Atualizado em:** 2026-11-07 · autor: @Guss
- **Extraído em:** 2026-11-09
- **Observação:** diagrama convertido para mermaid (fonte SVG original em `diagrama-hub-disciplinas.jsx`). Nó do widget: `5f60697a-9777`.

## Resumo executivo

**Zonari** é o produto: um sistema de segurança comunitária por bairro que cruza boletins de ocorrência da SSP-SP com relatos dos próprios moradores dentro de uma grade de hexágonos (H3), para apontar onde a atenção é necessária agora — não o bairro inteiro.

- **Para quem:** o morador usa no dia a dia para saber o nível de atenção do espaço onde mora e circula (um hexágono e seus pontos de atenção) e do trajeto de quem ele ama; a prefeitura e a guarda municipal usam o painel de hexágonos como sinal de alerta; condomínios e empresas contratam planos em grupo.
- **Diferencial:** não é um mapa de crime que só reage ao que já aconteceu — é um sistema de confiança comunitária, com peso por confirmação de vizinhos e um círculo de proteção sem localização em tempo real, vendido como "cuidar de quem é seu", não como medo.
- **Status nesta etapa:** nome, conceito e arquitetura por disciplina fechados nesta sessão. Falta validar com 2–3 moradores reais antes do pitch e confirmar com o professor Reinaldo o que a disciplina de GenAI vai exigir.

## O problema

Segurança pública é, de forma consistente, a maior preocupação do brasileiro — não um palpite, é o que pesquisas mostram mês após mês.

- Na edição de outubro de 2026 do *What Worries the World* (Ipsos/Ipec), crime e violência lidera com 46% das menções — recuo de 6 pontos sobre setembro, mas ainda em 1º lugar; corrupção vem em 2º. [Times Brasil](https://timesbrasil.com.br/brasil/corrupcao-passa-a-ser-a-segunda-maior-preocupacao-dos-brasileiros-diz-ipsos/)
- Ao longo de 2026 o indicador oscilou entre 41% e 52%, sempre na liderança. [SBT News](https://sbtnews.sbt.com.br/noticia/brasil/quase-metade-dos-brasileiros-cita-crime-e-violencia-como-principal-preocupacao-corrupcao-aparece-em-2-lugar) · [Portal Tela](https://www.portaltela.com/noticias/politica/2026/02/27/49-dos-brasileiros-apontam-crime-e-violencia-como-principais-preocupacoes/)
- O Brasil está acima da média mundial: no levantamento global da Ipsos, 45% dos brasileiros citam crime e violência contra 32% da média dos 30 países pesquisados. [Poder360](https://www.poder360.com.br/poder-pesquisas/crime-e-violencia-sao-a-maior-preocupacao-dos-brasileiros-diz-ipsos/)

No cotidiano, o que mais pesa costuma ser mais concreto do que a estatística nacional: medo de andar a pé à noite, furto de celular na rua, golpe digital e falta de informação confiável sobre o que está acontecendo no próprio entorno.

## Proposta de valor e diferencial

Quatro elementos sustentam o produto, do dado à marca.

**Grade hexagonal (H3).** O H3 é o sistema de indexação hexagonal e hierárquico que a Uber criou e abriu como código aberto, usado para agrupar eventos espaciais em células de tamanho comparável em qualquer cidade. [Uber Engineering](https://www.uber.com/en-US/blog/h3/) Isso resolve o problema do bairro: um hexágono é menor que um bairro inteiro e maior que um endereço, então o alerta não estigmatiza a região toda — só o espaço onde o problema realmente acontece.

**Três camadas de dado por hexágono**

1. Oficial — boletins de ocorrência da SSP-SP.
2. Colaborativo — relato do morador: poste apagado, rua deserta, ponto de referência.
3. Contexto — horário do dia, que muda o risco percebido.

**Confiança no relato.** Cada relato colaborativo ganha peso pela confirmação de outros moradores ("3 pessoas confirmaram"), para reduzir trote e evitar que um hexágono seja rotulado à toa — isso também sustenta o argumento de IA responsável na banca.

**Círculo de proteção.** Família e amigos entram no mesmo círculo e veem o nível de risco do caminho uns dos outros, sem compartilhar localização em tempo real — ninguém de fora vê, e nada fica salvo depois do trajeto.

**Marca por pertencimento.** A comunicação não vende "mapa de crime", que afasta e estigmatiza — vende "cuidar de quem é seu", com selo de vizinho vigilante e metas coletivas do bairro.

## Nome e posicionamento de marca

O nome escolhido é **Zonari** — empresa e produto com a mesma marca. Vem de "zona", a mesma lógica dos hexágonos: cada zona (hexágono) tem seu próprio nível de atenção.

**Slogan:** "Zonari: cuidar de quem é seu."

**Tom de voz:** acolhedor e comunitário — nunca alarmista; linguagem de "atenção", nunca de "perigo" ou "zona de risco", para não estigmatizar bairro nem desvalorizar imóvel.

## Empresa e como se apresentar

**Nome da empresa: Zonari é a marca única, para empresa e produto.** O enunciado trata a equipe como uma startup de engenharia; manter um nome só reduz o que a banca precisa lembrar e reforça o slogan. Marcas como Nubank e QuintoAndar fazem a mesma coisa: um nome só para empresa e produto.

**Linha de abertura do pitch (bloco 01 do roteiro):**

> "Somos a Zonari, startup de engenharia que ajuda bairros a cuidar de quem é seu."

**Como se apresentar sendo um time de uma pessoa só.** Não esconda que é solo — isso é um ponto a favor quando bem contado, não uma desculpa. A rubrica avalia funcionalidade ponta a ponta e valor entregue, não tamanho de equipe, então o pitch não precisa se justificar por ser um time pequeno.

**Linha de fechamento (bloco 06, Time e próximos passos):**

> "Eu sou o Gustavo Assumpção, fundador e único integrante da Zonari — já levei três produtos do zero à produção sozinho, e esse é o quarto. O que falta agora é [validar com mais moradores / fechar o contrato piloto com a prefeitura — ajustar conforme o status real]."

Essa linha faz duas coisas ao mesmo tempo: explica o time sem pedir desculpas e usa a sua experiência já construída como prova de que o MVP vai sair do papel.

## Fontes de dados

| Fonte | O que oferece | Período | Observação |
| --- | --- | --- | --- |
| [Portal de Transparência SSP-SP](http://www.ssp.sp.gov.br/transparenciassp/) | Boletins de Ocorrência por categoria (furto de celular, roubo, feminicídio, homicídio etc.), agrupados por mês/ano | Varia por categoria — furto de celular 2010–2022, feminicídio 2015–2022 [USP/ICMC](https://repositorio.usp.br/bitstreams/7d743bb3-5749-4c88-972e-3f975c0ad620) | Nível de detalhe geográfico varia por categoria; é o dado "cru" que alimenta o pipeline |
| Infocrim | BOs via Registro Digital de Ocorrências, Delegacia Eletrônica e Polícia Militar (exceto delegacias especializadas) | Contínuo | Fonte complementar à SSP-SP |
| [SPSafe (USP)](https://sol.sbc.org.br/index.php/dsw/article/view/25504) | Dataset já padronizado de BOs, com inconsistências tratadas | 2003–2022 | Histórico, não é tempo real — bom para treinar padrões, não para o alerta do dia |
| Relatos dos moradores (próprios) | Poste apagado, rua deserta, ponto de referência | Tempo real | Só conta para o hexágono depois de confirmado por outro morador |

Ressalva importante: boletim de ocorrência não é igual a crime que aconteceu. Estudos sobre o tema no estado apontam que muitas vítimas não chegam a registrar boletim, ou seja, há subnotificação. [Sou da Paz](https://soudapaz.org/wp-content/uploads/2019/11/relat_rio_roubos_final.pdf) Isso não é um problema escondido: é argumento técnico para a disciplina de Dados, que precisa tratar e documentar essa limitação, não escondê-la.

## Como as sete disciplinas se encaixam

```mermaid
flowchart TB
    hub["Zonari — MVP<br/>segurança comunitária<br/>por hexágono (H3)"]
    dados["Dados · Ana<br/>Airflow coleta e limpa os BOs da SSP por hexágono e hora"]
    rpa["RPA · Cibele<br/>Robô baixa os BOs da SSP (sem API) e valida o formato"]
    genai["GenAI · Reinaldo<br/>IA lê relatos e escreve o aviso do hexágono (a fechar)"]
    visao["Visão · Wilians<br/>OCR do comprovante de residência define o hexágono do morador"]
    devops["DevOps · Gabriel<br/>Deploy no Azure, CI/CD, LGPD e acesso separado p/ GCM"]
    maker["Maker Lab · Caio<br/>Redesenha um poste com QR code para reportar sem o app"]
    bi["BI &amp; Pitch · Henio<br/>Lean Canvas, preço e pitch: prefeitura, condomínio e cidadão"]
    hub --> dados
    hub --> rpa
    hub --> genai
    hub --> visao
    hub --> devops
    hub --> maker
    hub --> bi
```

Um único MVP atravessa as sete disciplinas da GS: o Zonari nasce do pipeline de Dados, ganha automação por RPA, inteligência por GenAI, cadastro por Visão, vai ao ar por DevOps, ganha um componente físico pelo Maker Lab e se defende no pitch de BI.

| Disciplina | Professor(a) | Papel no MVP |
| --- | --- | --- |
| Big Data Architecture & Data Integration | Ana Machado | Pipeline Airflow que baixa, limpa e agrega os BOs da SSP/SPSafe por hexágono e horário |
| Robotic Process Automation | Cibele Ribeiro | Robô UiPath baixa os boletins da SSP (sem API) e valida o formato — diagnóstico RPA vs. API documentado |
| Generative AI for Engineering | Reinaldo Ramos | IA que lê relatos e notícias locais e escreve o aviso do hexágono — escopo final a combinar com o professor |
| Applied Computer Vision | Wilians Souza | OCR do comprovante de residência no cadastro, para achar o hexágono do morador automaticamente |
| Secure DevOps Tools & Cloud Computing | Gabriel Arcanjo | Deploy no Azure com CI/CD, LGPD by design e controle de acesso separado para morador e GCM |
| Project-Based Maker Lab | Caio Sousa | Redesenho de um poste de iluminação com QR code, para reportar um problema sem precisar abrir o app |
| Business Intelligence & Startup Development | Henio Scheidt | Lean Canvas, precificação e o vídeo-pitch para prefeitura, condomínios e cidadão |

O ponto mais sensível é GenAI: a entrega da disciplina ainda está em aberto no documento oficial, então o escopo acima é uma proposta a confirmar direto com o professor Reinaldo.

## Modelo de negócio

Três pagantes sustentam o Zonari — nenhum deles sozinho fecha a conta, mas juntos cobrem o produto inteiro.

| Segmento | O que compra | Dor que resolve | Preço indicativo |
| --- | --- | --- | --- |
| Prefeitura / Guarda Municipal | Painel de hexágonos + relatos confirmados como sinal de alerta | Não enxergar os pontos de atenção reais, só a estatística | Licença mensal por região coberta |
| Condomínios e empresas | Plano em grupo para moradores/funcionários | Falta de canal confiável de segurança do entorno | Assinatura por unidade/funcionário |
| Cidadão | Plano premium (círculo de proteção ampliado, alertas por horário) | Medo de andar no próprio bairro sem informação | Freemium — plano gratuito + upgrade opcional |

**Esboço do Lean Canvas**

| Bloco | Conteúdo |
| --- | --- |
| Problema | Segurança é a maior preocupação do brasileiro, mas o cidadão só vê o bairro inteiro como "perigoso" ou "seguro" — sem granularidade nem confiança no dado |
| Segmentos de cliente | Moradores de bairro, prefeitura/GCM, condomínios e empresas |
| Proposta de valor única | Atenção por hexágono, não por bairro — com confiança comunitária e sem expor localização |
| Solução | App com grade H3, 3 camadas de dado, círculo de proteção e painel para prefeitura |
| Canais | App stores, parcerias com associações de bairro, licitação/contrato com prefeitura |
| Fontes de receita | Licença municipal, assinatura condomínio/empresa, premium cidadão |
| Estrutura de custos | Hospedagem Azure, pipeline de dados, moderação de relatos |
| Métricas-chave | Hexágonos ativos, relatos confirmados por semana, tempo médio de confirmação, contratos com prefeitura |
| Vantagem injusta | Camada colaborativa com confiança por confirmação — quanto mais usuários, mais difícil de copiar |

## Estratégia comercial e de marketing

O pitch não vende "mapa de crime" — vende a sensação de estar cuidando de quem você ama.

**Narrativa do pitch (storytelling):** comece pela pessoa, não pela tecnologia — alguém que mudou de rota numa noite porque o Zonari avisou, ou um filho que avisou a mãe pelo círculo de proteção sem precisar ligar. Só depois mostre o hexágono, o dado e a tela.

**Como convencer a banca**

- O problema é verificável e enorme: segurança lidera as preocupações do brasileiro há anos (ver seção O problema).
- O modelo de negócio fecha a conta, respondendo direto à crítica do enunciado sobre soluções que morrem por falta de "quem paga".
- IA responsável é argumento explícito, não só conformidade: o peso por confirmação evita que o produto vire ferramenta de estigma.

**Objeções prováveis e como responder**

| Objeção | Resposta |
| --- | --- |
| "Isso estigmatiza bairro pobre e derruba preço de imóvel" | Linguagem de "atenção", nunca "perigo"; hexágono é menor que bairro, então não rotula a região toda |
| "Boletim de ocorrência está desatualizado/incompleto" | É argumento técnico documentado na disciplina de Dados — o pipeline trata e expõe a limitação, não esconde |
| "Relato colaborativo vira trote ou fake news" | Peso por confirmação de outros moradores antes de um relato valer no hexágono |
| "Por que a prefeitura pagaria por isso?" | O painel de hexágonos entrega o que ela não tem hoje: sinal cruzado entre dado oficial e o que o morador realmente vê |
| "Como monetiza sem virar um Waze do crime?" | Freemium para o cidadão + contrato institucional (prefeitura, condomínio) carregam a conta, não o cidadão sozinho |

## Riscos e mitigações

| Risco | Mitigação |
| --- | --- |
| Estigma de bairro / desvalorização de imóvel | Linguagem de "atenção", hexágono menor que bairro, nunca "zona de perigo" |
| Trote ou relato malicioso | Peso por confirmação de outros moradores antes do relato valer |
| LGPD — dado de localização e de denúncia | Círculo de proteção sem localização em tempo real; nada salvo após o trajeto; dados pessoais minimizados |
| Dados oficiais desatualizados ou incompletos | Pipeline documenta a defasagem; o peso maior do hexágono vem do cruzamento com o relato recente do morador |
| Viés em quem reporta mais (bairros com mais app, menos app) | IA só roda nos hexágonos de maior incidência combinada (oficial + colaborativo), não por volume de uso isolado |

## Próximos passos até 19/11

Faltam 10 dias (hoje é 9/11, prazo é 19/11 às 23h55). Abaixo, o que cada disciplina exige oficialmente, já aplicado ao Zonari.

| Disciplina (professor) | Pontos | O que entregar (oficial) | Ação pro Zonari |
| --- | --- | --- | --- |
| GenAI — Reinaldo Ramos | 14 | Ainda **TBD** no documento oficial — a atividade não está definida | Marcar conversa com o professor essa semana; levar proposta: IA que lê relatos e escreve o aviso do hexágono, ou detecta padrões nos hexágonos de maior incidência |
| Dados — Ana Machado | 14 (pipeline 8 · doc 6) | Repositório com pipeline (scripts/DAGs) + instruções; diagrama de arquitetura e dicionário de dados; prints/vídeo do pipeline rodando — 1 PDF + link do repo | Pipeline Airflow que baixa e limpa os BOs (SSP-SP/SPSafe), agrega por hexágono H3 e horário; gerar diagrama e dicionário das tabelas de saída |
| BI & Pitch — Henio Scheidt | 14 (pitch 7 · MVP 7) | Vídeo-pitch até 5 min com demo; Lean Canvas consolidado (9 blocos); modelo de negócio; MVP em URL pública + repo + Ficha Técnica — 1 PDF com links clicáveis | Fechar o Lean Canvas (já esboçado neste doc), gravar o pitch no roteiro de 6 blocos, montar a Ficha Técnica do MVP |
| Visão — Wilians Souza | 14 (processamento 3 · extração 4 · integração 3 · testes 3 · doc 1) | Repo com pipeline de OCR funcional para 3 empresas (ex. Enel, Sabesp, Claro); documentos sintéticos de teste sem dado pessoal real; PDF com técnicas/métricas/limitações | OCR do comprovante de residência no cadastro, pra achar o hexágono do morador; gerar comprovantes fictícios de teste pras 3 empresas |
| RPA — Cibele Ribeiro | 14 (doc 3 · vídeo 3 · automação 8) | Relatório PDF (escolha do processo + assessment + business case); automação no UiPath (.xaml); vídeo até 3 min — tudo em .zip pelo Teams | Diagnóstico RPA vs. API documentado (SSP não tem API, só download); robô que baixa e valida o formato dos boletins |
| DevOps — Gabriel Arcanjo | 14 (deploy 3,5 · CI/CD 3 · segurança 3 · monitoramento 3 · custo/doc 1,5) | Repo com GitHub Actions; URL pública no Azure App Service; PDF com arquitetura, evidências e estimativa de custo; Ficha Técnica abrindo o README | Deploy do MVP no Azure, CI/CD, segredos fora do código, acesso separado morador x GCM, Application Insights com alerta |
| Maker Lab — Caio Sousa | 14 + bônus até +1 | Diagnóstico (fotos, medidas, quem é afetado); CAD do original e do redesign; ao menos 1 peça a laser e 1 em 3D; antes/depois com ODS; publicação **obrigatória** no MakerWorld | Escolher o objeto (ex.: poste de iluminação) e redesenhar com QR code pra reportar sem abrir o app; fotografar, modelar, fabricar e publicar |

**Pendências que cruzam mais de uma disciplina:**

- [ ] Validar o conceito com 2–3 moradores reais antes de fechar o pitch
- [ ] Fechar a Ficha Técnica do MVP — usada tanto por BI quanto por DevOps
- [ ] Confirmar com o Reinaldo o escopo real de GenAI (é o único ainda em aberto no documento oficial)
