# IA Generativa (GS CitizenTech, disciplina GenAI)

CLI Python que usa LLM (OpenRouter, `requests`) para (1) gerar o aviso JSON de um hexágono H3 a partir de relatos + agregados de BO e (2) responder dúvidas sobre o Zonari (bot com recuperação por IDF). Enunciado: `docs/oficial/desafio-gs-citizentech.md`. Briefing da aula: `_material-aula.md`. Uso/arquitetura/ética: `README.md`.
Rodar tudo de DENTRO desta pasta (`python -m zonari_ia ...`, `python -m pytest`, `python -m evidencias.gerar`).

## Mapa (fluxo)

`config` (env + `.env` parser próprio) -> `llm.py` (único ponto de rede: retry 1/2/4 s só em 429/5xx/rede, fallback de modelo, 401/403 sem retry, `extrair_json`, `gerar_json` = Pydantic + regras + 1 reparo, log em `logs/llm.jsonl` sem conteúdo).
Aviso: `anonimizar` -> `prompts.mensagens_aviso` (+ `prompts/aviso_system.md`) -> `llm.gerar_json(AvisoHexagono, validar_aviso)` -> `aviso.gerar_aviso` (sinais de entrada, fallback) => `ResultadoAviso`.
Bot: `recuperacao` (seções `##` de `base_conhecimento/*.md`, id `arquivo.md#Seção`) -> `bot.Bot.perguntar` (`prompts/bot_system.md`, janela `podar`).
`schemas.py` contratos; `regras.py` regras + `aviso_fallback`; `catalogo.py` comando `modelos`; `__main__.py` CLI. `tests/` (41, HTTP mockado via `requests.post`), `evidencias/gerar.py` (chamadas reais; exige chave), `dados/` (4 hexágonos fictícios).

## Regras não óbvias (o que quebra se mexer errado)

- Anonimizar SEMPRE antes de montar o prompt; a re-checagem na saída (`contem_dado_pessoal`) só pega padrões estruturados, não nomes.
- Regra de negócio fica em `regras.py`, não no prompt. `precisa_moderacao` nunca é publicável (`ResultadoAviso.publicavel`). Sinais na entrada (dado pessoal, alarmismo, injection) forçam moderação mesmo com saída boa do modelo.
- Falha do modelo/validação => `aviso_fallback` (template neutro, `relatos_considerados=[]`, moderação). `LLMAuthErro` NÃO cai em fallback (propaga).
- Limiares de nível (`regras.py`): elevado >=10 volume e >=3 relatos; moderado >=4; baixo <=19. Mudar exige ajustar prompt, README e testes.
- Os testes patcham `requests.post` e `llm.ARQUIVO_LOG`; `Config.backoff=(0,0,0)` evita sleep. Não chamar rede em teste.
- Bot sem trecho relevante NÃO chama o modelo (`recuperar` devolve `[]`; cobertura mínima 0,4). Fontes devem estar entre os ids enviados.
- Base de conhecimento: só fato do repo; o que não existe fica marcado `[PLANEJADO]`. O app final (React + Supabase) NÃO existe; não afirmar o contrário.
- `response_format` é opcional (recusa 4xx => repete sem); a garantia é Pydantic. Modelos padrão vêm do catálogo de 09/11/2026 (não testados com chave aqui).
- Chave só por env/`.env` (ignorado). Nunca imprimir/gravar. Limite de 300 linhas por arquivo (teto 500).

## Pendências reais

Evidência real (`evidencias/execucao_<data>.md`) depende de `OPENROUTER_API_KEY`: rodar `python -m evidencias.gerar` e commitar o resultado. Sem integração com o app/pipeline de Dados (BOs fictícios).
