# IA Generativa (GS CitizenTech, disciplina GenAI)

CLI Python que usa LLM (OpenRouter, `requests`) para (1) gerar o aviso JSON de um hexágono H3 a partir de relatos + agregados de BO e (2) responder dúvidas sobre o Zonari (bot com recuperação por IDF). Enunciado do portal: `docs/oficial/genai-enunciado-portal.md` (entrega = link do repo; o README tem a tabela item do enunciado -> onde está atendido). Geral: `docs/oficial/desafio-gs-citizentech.md`. Briefing da aula: `_material-aula.md`. Uso/arquitetura/ética: `README.md`.
Rodar tudo de DENTRO desta pasta (`python -m zonari_ia ...`, `python -m pytest`, `python -m evidencias.gerar`).

## Mapa (fluxo)

`config` (env + `.env` parser próprio) -> `llm.py` (único ponto de rede: retry 1/2/4 s só em 429/5xx/qualquer `requests.RequestException`, fallback de modelo, 401/403 (inclusive HTTP 200 com `error.code` 401/403) sem retry, payload com `reasoning.exclude`, `extrair_json` remove `<think>`, `extrair_json`, `gerar_json` = Pydantic + regras + 1 reparo + `ultimo_recurso` opcional, log em `logs/llm.jsonl` sem conteúdo).
Aviso: `anonimizar` -> `prompts.mensagens_aviso` (+ `prompts/aviso_system.md`) -> `llm.gerar_json(AvisoHexagono, validar_aviso)` -> `aviso.gerar_aviso` (sinais de entrada, fallback) => `ResultadoAviso`.
Bot: `recuperacao` (seções `##` de `base_conhecimento/*.md`, id `arquivo.md#Seção`) -> `bot.Bot.perguntar` (`prompts/bot_system.md`, janela `podar`).
`schemas.py` contratos; `regras.py` regras (alarmismo/injeção por stems sobre texto sem acento) + `aviso_fallback`; `catalogo.py` comando `modelos`; `__main__.py` CLI. `tests/` (83, HTTP mockado via `requests.post`), `evidencias/prints.py` (`python -m evidencias.prints`: PNGs reais da CLI via playwright, que não é dependência do projeto; viewport mobile 390px), `evidencias/gerar.py` (chamadas reais; exige chave; throttle `ZONARI_THROTTLE_S`=3,5 s; rc 2 sem chave, rc 3 se nenhuma resposta real do modelo, sem gravar arquivo; `--so-avisos` roda só os 4 avisos e grava `execucao_<data>_avisos.md`, sem tocar a execução do bot), `dados/` (4 hexágonos fictícios).

## Regras não óbvias (o que quebra se mexer errado)

- Anonimizar SEMPRE antes de montar o prompt; a re-checagem na saída (`contem_dado_pessoal`) só pega padrões estruturados, não nomes.
- Regra de negócio fica em `regras.py`, não no prompt. `precisa_moderacao` nunca é publicável (`ResultadoAviso.publicavel`). Sinais na entrada (dado pessoal, alarmismo, injection) forçam moderação mesmo com saída boa do modelo.
- Resumo >280 após o reparo: `regras.cortar_resumo` (última frase completa `.!?`, senão última palavra + `…`) via `ultimo_recurso`; revalida Pydantic + regras (corte não fura vocabulário/anonimização) e registra `corte_deterministico_aplicado` em `meta.falhas`; origem continua `modelo`.
- Falha do modelo/validação => `aviso_fallback` (template neutro, `relatos_considerados=[]`, moderação). `LLMAuthErro` NÃO cai em fallback (propaga).
- Limiares de nível (`regras.py`): elevado >=10 volume e >=3 relatos; moderado >=4; baixo <=19. Mudar exige ajustar prompt, README e testes.
- Os testes patcham `requests.post` e `llm.ARQUIVO_LOG`; `Config.backoff=(0,0,0)` evita sleep. Não chamar rede em teste.
- Bot sem trecho relevante NÃO chama o modelo (`recuperar` devolve `[]`; cobertura mínima 0,4). Fontes devem estar entre os ids enviados.
- Base de conhecimento (11 arquivos, cobre uso do app: conta, casa, mapa, relatos, círculo, localização ao vivo, chat, exclusão): só fato do repo; o que não existe fica marcado `[PLANEJADO]`. O app real é React + FastAPI (Supabase só como Postgres) e já usa esta IA; não afirmar recurso do app que o código não tem.
- `response_format` é opcional (recusa 4xx => repete sem e `llm.SEM_RESPONSE_FORMAT` lembra o modelo no processo; testes limpam o set no conftest); a garantia é Pydantic. Modelos padrão existem no catálogo (10/11/2026) e foram exercitados com chave; os free dão 429/`SSLError` com frequência.
- Chave só por env/`.env` (ignorado). Nunca imprimir/gravar. Limite de 300 linhas por arquivo (teto 500).

- Todos os prints de evidência (CLI e app) em viewport mobile (390px). `evidencias/prints/`: 01-03 e 05-07 CLI; 03, 05 e 06 com resposta real de modelo em 13/11/2026; 08, 09 e 10 app integrado (aviso do hexágono; chat com resposta e fontes; chat sem resposta); 11 chat em produção no Azure (14/11, resposta real com fontes, conta temporária excluída). O 04 (aviso com anonimização) é resposta real do modelo de 14/11 (`origem=modelo`, `publicavel=False`); regerar com `.venv/Scripts/python -m evidencias.prints 04_aviso_anonimizacao` (playwright só no .venv) e só substituir se sair `origem=modelo`. O 09 foi tirado com o app local (`app/backend`, SQLite isolado via `DATABASE_URL`, usuário de teste, uvicorn porta 8799), sem editar `app/`.

## Pendências reais

Evidência real (parcial por 429/SSL/vazio): bot e avisos em `evidencias/execucao_2026-11-10.md` (1 de 4 avisos por modelo); avisos em `evidencias/execucao_2026-11-11_avisos_1.md` e `_2.md` (3 de 4 por rodada; somadas, os 4 hexágonos têm resposta real; hex 3 com dado pessoal+injeção só em `_2`, não publicável). Ver README seção 7. Integrada ao app em `app/backend/zonari_api/ia` (aviso do hexágono e chat; BOs e relatos reais da semente do app). A pasta `dados/` segue fictícia e o pipeline de Dados não chama a IA. A imagem do app copia só `zonari_ia/` e `base_conhecimento/`: arquivo novo fora dessas pastas não chega ao container. Mudar assinatura de `gerar_aviso`/`Bot` ou `schemas` quebra `ia/infra.py` do app.
