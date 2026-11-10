# Zonari — Prompt de PoC para o Lovable

- **Fonte:** https://claude.ai/artifact/LB31ex4HusKtfz54e7JnA3
- **Atualizado em:** 2026-11-08 · autor: @Guss
- **Extraído em:** 2026-11-09

## Visão geral do PoC

Este é um protótipo clicável do **Zonari**, pra validar a experiência antes de construir o MVP de verdade na GS. Não precisa de dado real nem integração — só precisa parecer de verdade.

- **O que é:** app de segurança comunitária por bairro, organizado em hexágonos, onde o morador vê o nível de atenção do próprio quarteirão, reporta o que vê e confirma relatos de outros vizinhos.
- **Pra quem:** morador de bairro em São Paulo que quer saber o que está rolando perto de casa sem abrir um mapa de crime alarmista.
- **O que esse PoC precisa provar:** que a navegação por hexágono é intuitiva, que reportar e confirmar uma ocorrência é rápido (poucos toques), e que o círculo de proteção passa confiança sem parecer invasivo.

## Escopo

**Entra no PoC:**

- Tudo com dado fictício/mock, direto no banco do Lovable (Supabase)
- Autenticação simples (e-mail/senha ou magic link)
- Mapa ou grade de hexágonos com nível de atenção pré-calculado (não precisa calcular de verdade)
- Criar e confirmar relatos
- Lista do círculo de proteção com dados fictícios

**Fica de fora (não construir agora):**

- Integração real com dados da SSP-SP/SPSafe
- Pipeline de dados (Airflow), robô RPA ou OCR de comprovante
- Deploy em produção, CI/CD, múltiplos ambientes
- Compartilhamento de localização real em tempo real — o círculo de proteção mostra só um nível de risco por pessoa, nunca um ponto no mapa

## Telas e fluxo

| # | Tela | O que mostra |
| --- | --- | --- |
| 1 | Login / Onboarding | E-mail/senha simples; primeira vez pede o hexágono de casa (endereço ou escolha no mapa) |
| 2 | Mapa do bairro (Home) | Grade de hexágonos coloridos por nível de atenção (verde/amarelo/laranja — nunca vermelho forte); toque abre o hexágono |
| 3 | Detalhe do hexágono | Nível de atenção atual, lista de relatos recentes com contagem de confirmações, botão "Confirmar" em cada relato, botão "Fazer um relato" |
| 4 | Novo relato | Tipo de ocorrência (poste apagado · rua deserta · ponto de referência · outro), descrição curta, hexágono já pré-selecionado, botão enviar |
| 5 | Círculo de proteção | Lista de pessoas no círculo, nível de risco do caminho de cada uma (texto, nunca localização no mapa), botão convidar |
| 6 | Perfil | Nome, hexágono de casa, histórico de relatos feitos |

**Fluxo principal:** Login → Mapa do bairro → toca num hexágono → vê os relatos → confirma um relato de outro vizinho OU cria um novo → volta pro mapa, que atualiza a cor do hexágono.

## Modelo de dados (mock)

Simplificado só pro PoC — nada disso precisa ser o pipeline real.

| Tabela | Campos |
| --- | --- |
| `hexagonos` | id, nome_referencia (ex: "Rua Augusta, quarteirão 200"), nivel_atencao (baixo/medio/alto), lat, lng |
| `relatos` | id, hexagono_id, tipo (poste_apagado · rua_deserta · ponto_referencia · outro), descricao, confirmacoes (número), criado_em |
| `usuarios` | id, nome, hexagono_casa_id |
| `circulo` | usuario_id, membro_id, nivel_risco_caminho (texto) |

Popular `hexagonos` e `relatos` com uns 8–10 registros fictícios cobrindo os três níveis de atenção, pra grade não ficar toda verde nem toda vermelha.

## Tom visual e de marca

- **Cores:** paleta acolhedora — verdes, azuis e tons terrosos; evitar vermelho vivo ou preto pesado, que soam "alerta/perigo"
- **Linguagem:** sempre "atenção", nunca "perigo", "risco alto" ou "zona de crime"
- **Slogan:** "Zonari: cuidar de quem é seu"
- **Personalidade:** acolhedor e comunitário, como um vizinho atento — nunca alarmista ou policialesco

## Prompt pronto para colar no Lovable

```markdown
Construa um protótipo clicável (PoC) de um app chamado Zonari: segurança comunitária por bairro, organizada em hexágonos, onde o morador vê o nível de atenção do próprio quarteirão e reporta/confirma ocorrências junto com os vizinhos. Tom: acolhedor e comunitário, nunca alarmista — use sempre a palavra "atenção", nunca "perigo" ou "risco alto". Slogan: "Zonari: cuidar de quem é seu". Paleta de cores em verdes/azuis/terrosos, sem vermelho vivo.

Telas:
1. Login/Onboarding simples (e-mail e senha), pedindo o hexágono de casa no primeiro acesso.
2. Mapa do bairro: grade de hexágonos coloridos por nível de atenção (baixo/médio/alto), toque abre o hexágono.
3. Detalhe do hexágono: nível de atenção, lista de relatos recentes com contagem de confirmações, botão "Confirmar" em cada relato, botão "Fazer um relato".
4. Novo relato: tipo (poste apagado, rua deserta, ponto de referência, outro), descrição curta, hexágono pré-selecionado, botão enviar.
5. Círculo de proteção: lista de pessoas, nível de risco do caminho de cada uma em texto (nunca localização em tempo real no mapa), botão convidar.
6. Perfil: nome, hexágono de casa, histórico de relatos.

Fluxo principal: Login → Mapa do bairro → toca num hexágono → vê relatos → confirma um relato OU cria um novo → volta pro mapa, que atualiza a cor do hexágono.

Modelo de dados (use o Supabase do próprio Lovable, com dados fictícios):
- hexagonos: id, nome_referencia, nivel_atencao, lat, lng
- relatos: id, hexagono_id, tipo, descricao, confirmacoes, criado_em
- usuarios: id, nome, hexagono_casa_id
- circulo: usuario_id, membro_id, nivel_risco_caminho

Popule hexagonos e relatos com uns 8–10 registros fictícios cobrindo os três níveis de atenção.

Fora de escopo agora: integração real com dados da SSP-SP, pipeline de dados real, robô de automação, OCR real, deploy em produção. É só um protótipo clicável pra validar a experiência.
```
