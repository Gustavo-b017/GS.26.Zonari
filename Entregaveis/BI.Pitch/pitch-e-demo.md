# Roteiro do pitch e da demo

Vídeo de até 5 min, link público, o autor falando em todos os blocos (critérios em `docs/oficial/desafio-gs-citizentech.md`, seção 4.3). Frases de abertura e fechamento estão em `docs/canvas/plano-do-produto.md` (seções "Empresa e como se apresentar").

Entrega individual [DECIDIDO 2026-11-14]: o Gustavo fala todos os blocos abaixo. O projeto não tem equipe; o requisito de participação de todos os integrantes é cumprido com 1 integrante.

## Pitch em 6 blocos (4:40, com 20 s de folga)

| Bloco | Tempo | O que dizer (fatos já documentados) |
|---|---|---|
| 1. Problema e cidadão | 0:35 | Segurança lidera as preocupações do brasileiro (Ipsos, out/2026: 46%). Conheça a Ana, 24 anos, que desce na estação Santana às 23h e precisa escolher entre duas ruas; 56,8% das mulheres temem andar pela vizinhança à noite (FBSP/Datafolha, 2026). O aviso que ela tem é do grupo do bairro, sem data nem confirmação. Abertura: "Somos a Zonari, startup de engenharia que ajuda bairros a cuidar de quem é seu." Personas são arquétipos (`validacao/personas.md`); não dizer que são pessoas entrevistadas. |
| 2. Solução e valor | 0:30 | Atenção por hexágono de ~170 m. Relato só conta depois de outro morador confirmar. Sem rastreio de localização: posição do círculo só com consentimento e expira em 2 min. |
| 3. Demo do MVP | 2:00 | Roteiro abaixo, no celular ou em janela de 360 px, na URL pública. |
| 4. Modelo de negócio | 0:45 | Três pagantes: cidadão (premium), condomínio (por unidade), prefeitura (licença). Custo de operação mínima R$ 705,76 por mês; a conta fecha com 1 condomínio de 100 unidades + 40 assinantes (`modelo-de-negocio.md`). Dizer que são premissas. |
| 5. Impacto e ODS | 0:25 | ODS 11 (meta 11.7) e ODS 9. Indicadores: hexágonos ativos, relatos confirmados por semana, tempo de confirmação (`indicadores.md`). Baseline real: 10.100 hexágonos cobertos pelo pipeline. |
| 6. Autor e próximos passos | 0:25 | Quem somos. Não citar CP1 e CP2 como base do Zonari: foram sobre outro projeto (Yamanashi), sem relação; só estão anexados porque o enunciado pede o histórico (`lean-canvas.md`, "CP1, CP2 e o que mudou pelo caminho"). O que as personas mostraram: a Célia, que cuida do pai, paga pelo círculo; o Marcos, síndico da Mooca, só leva à assembleia depois de um piloto gratuito. Próximo passo: piloto de 60 dias com um condomínio. Não afirmar teste com moradores reais. |

Hipóteses e evidências públicas no PDF (seção Validação). Se houver entrevista de campo real em `validacao/resultados.md`, citar só o que está registrado.

## Demo: fluxo central em 2 min

Preparar antes: duas contas de demonstração já criadas (A e B), conta A sem casa cadastrada, foto de comprovante sintético (`Entregaveis/BI.Pitch/demo/comprovante-sintetico.jpg`, gerada pelo gerador sintético (`Entregaveis/Visão.Computacional/sintetico/`) com endereço perto da Avenida Paulista: Rua Haddock Lobo, 306, Cerqueira César, CEP 01414-000; gabarito em `demo/gabarito.json`), segunda sessão em aba anônima para a conta B. PENDENTE: criar as contas na produção e ensaiar o fluxo.

| Tempo | Passo | Tela real |
|---|---|---|
| 0:00 | Entrar com a conta A | `EntrarScreen` ("Entrar", "Zonari: cuidar de quem é seu.") |
| 0:10 | Perfil, "Cadastrar minha casa", opção "Foto da conta de luz, água ou internet" | `PerfilScreen`, `CadastroCasaScreen` |
| 0:20 | Subir o comprovante sintético, conferir o endereço lido (OCR), confirmar, "Ver no mapa" | etapa revisão, depois sucesso |
| 0:40 | Mapa de calor: tocar o hexágono da casa; mostrar nível em texto, "Resumo por IA", registros do último ano | `MapaScreen`, `DetalheHexagono` |
| 1:10 | "Relatar": mirar na rua, "Confirmar local", tipo "Luz apagada", descrição, enviar | `PontosNoMapa`, `NovoPontoSheet` |
| 1:30 | Conta B (aba anônima): tocar o pin, "Confirmar"; o ponto passa a contar no hexágono | `ListaPontos` |
| 1:50 | Botão de chat: uma pergunta ("o que significa nível moderado?") ou mostrar o Círculo | `ChatBot` ou `CirculoScreen` |
| 2:00 | Fim | |

Regras: sem tela falsa; se a IA ou o OCR falhar ao vivo, gravar de novo (o app mostra mensagem neutra, mas o vídeo precisa do fluxo funcionando). O Círculo (código de convite, compartilhar localização) não cabe nos 2 min; citar em uma frase.

## Gravação (checklist do usuário)

- [ ] Ensaiar com cronômetro (limite 5:00).
- [ ] O autor aparece e fala todos os blocos.
- [x] Publicar o vídeo com acesso público e testar o link fora da conta (oembed 200; duração 8:45, acima do limite de 5:00).
- [x] Gravar a URL em `video/link.txt` e regerar o PDF.
