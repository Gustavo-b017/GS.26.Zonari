# Briefing: material da disciplina Generative AI for Engineering (FIAP, 4ESPR)

Origem (somente leitura): `G:/Outros computadores/Platinum Notebook/Conhecimentos/05_FIAP/inteligencia.artificial/ia.generativa/`
Tem `CLAUDE.md` próprio (vault de conceitos) e `moc.ia.generativa.md` (índice). Notas de conceito em `fundamentos.ia.generativa/`, `llms.api.openrouter/`, `contexto.saidas.estruturadas/`, `avaliacoes/`.

Ressalva: as pastas `avaliacoes/lab.checkpoint.*` contêm trabalho já feito pelo aluno (não do professor). Servem de referência de estilo, não de regra. O notebook `lab.checkpoint.contexto.longo/atividade.ipynb` foi executado com sucesso (LLM respondeu, `[OK]` nos critérios).

---

## 1. Mapa do material (aula -> tema -> arquivo)

| Aula | Tema | Arquivo(s) |
|---|---|---|
| 01 | Apresentação e ambiente Python | `ambiente.python/slides.apresentacao.curso.ambiente.python.pptx`; `pratica.hello.world.py`; `pratica.requirements.ambiente.python.txt` (numpy, pandas, matplotlib, jupyter); notas `ambiente.virtual.venv.md`, `jupyter.notebook.md`, `array.numpy.md` |
| 02 | Introdução à IA generativa | `fundamentos.ia.generativa/slides.introducao.ia.generativa.pptx`; `...complementar.pdf` (refs: Vaswani 2017, Goodfellow); `pratica.demo.api.py` + `pratica.requirements.demo.api.txt` (openai, requests); notas de fundamentos (token, transformer, LLM, difusão, GANs, viés e alucinação) |
| 03 | Machine Learning e Deep Learning | `dados.machine.learning/slides.conceitos.machine.learning.deep.learning.pptx`; notas `redes.neurais/*` e `dados.machine.learning/*` (classificação, regressão, clustering, outlier, vazamento de dados) |
| 04-06 | Dados para ML (NumPy, pandas, pré-processamento) | `dados.machine.learning/slides.dados.para.machine.learning.pptx`; `pratica.analise.dataset.nutrientes.ipynb`; `pratica.preprocessamento.exemplo.exercicio.ipynb`; `pratica.requirements.nutrientes.txt` |
| 07 | (sem material no diretório) | n/d |
| 08 | Modelos de linguagem e API | `llms.api.openrouter/slides.modelos.linguagem.api.pptx` (trade-off API x local, custo/latência/privacidade) |
| 09.1 | OpenRouter (gateway multi-modelo) | `llms.api.openrouter/slides.openrouter.gateway.multi.modelo.pptx`; `atividade.api.llm.openrouter.ipynb` (executado, com modelos gratuitos) |
| 09.3 | Chat com LLM (terminal ou WPF) | `llms.api.openrouter/slides.chat.com.llms.pptx`; `atividade.chat.com.llms.ipynb` (stub: "implemente chat de terminal com histórico e streaming, ou WPF") |
| 10 | Checkpoint: contexto longo | `avaliacoes/checkpoint.contexto.longo.zip` (enunciado: `lab.enunciado.contexto.longo/` com `TAREFA_TEAMS.md` (rubrica), `README_ALUNO.md`, `atividade.ipynb`, `dados/dossie_aurora.txt`, `dados/longbench_hotpotqa_exemplo.json`) |
| 11 | Saídas estruturadas | `contexto.saidas.estruturadas/slides.contexto.saidas.estruturadas.pptx` + 8 notas (saidas.estruturadas, json.sintaxe.e.parse, validacao.com.pydantic, allowlist.de.acoes, pipeline.llm.json.schema.regras.acao, prompt.injection, saida.do.llm.como.entrada.nao.confiavel) |
| Checkpoint 1 (ML, não-LLM) | Análise de diabetes (CDC) | `avaliacoes/lab.checkpoint.analise.diabetes/` (README, `baixar_dados.py`, notebook); zip de entrega |
| Notas-apoio | Redução de contexto | `avaliacoes/contexto.longo.e.reducao.de.contexto.md`, `relevancia.por.idf.md`, `deduplicacao.de.frases.md`, `avaliacao.de.cobertura.de.fatos.md`, `longbench.benchmark.de.contexto.longo.md` |

---

## 2. Stack e padrões ensinados

**SDK / HTTP**
- Aula 02 (`pratica.demo.api.py`): SDK `openai` direto (`gpt-3.5-turbo`) e `requests` para Hugging Face. Chave via `os.environ.get`, com aviso se ausente.
- Aula 09.1 slides e notas: SDK `openai` apontando para o gateway: `OpenAI(base_url='https://openrouter.ai/api/v1', api_key=os.environ['OPENROUTER_API_KEY'])`.
- Aula 09.1 notebook (código real): `requests.post` direto em `https://openrouter.ai/api/v1/chat/completions`, sem SDK.
- Checkpoint 10: `requests` direto. Sem SDK.
- Headers ensinados: `Authorization: Bearer <chave>` e `Content-Type: application/json`. Não há `HTTP-Referer` nem `X-Title`.

**Modelos usados em aula (IDs de 20/09/2026; o professor manda confirmar no catálogo)**
- Tabela da aula 09.1: `qwen/qwen3.8-27b:free`, `google/gemma-4-31b-it:free`, `cohere/north-mini-code:free`, `nvidia/nemotron-3.5-lightning:free` (1M de contexto), `nex-agi/nex-n2.5-pro:free`.
- `cohere/north-mini-code:free` é o "validado nesta aula" e o usado no checkpoint. Os demais "podem retornar 429".
- Slide: "Não fixe um modelo gratuito no material: escolha no catálogo atual."

**Configuração**
- Chave em variável de ambiente `OPENROUTER_API_KEY`. `.env` no `.gitignore`; `.env.example` contém só `OPENROUTER_API_KEY=`.
- Não há `python-dotenv` nas requirements. O aluno carrega o `.env` manualmente com `os.environ.setdefault`.
- Parâmetros no código: `timeout=60` (09.1) e `timeout=90` (checkpoint); `max_tokens=400` (só a resposta); `plugins: [{'id': 'context-compression', 'enabled': False}]`, para impedir compressão silenciosa do contexto pelo OpenRouter.
- `temperature` aparece só em conceito (`api.chat.completions.md`). Não é usado no código.
- Streaming aparece só como snippet do SDK `openai` (`stream=True`) nas notas. Não há código de streaming de aula funcional.

**Prompt**
- Mensagens em lista: `system` + `user`. System do checkpoint:
  `'Responda apenas com fatos sustentados pelo contexto. Nao invente. Preserve identificadores, nomes, datas e horarios exatamente como aparecem.'`
- User com delimitadores por rótulo: `f'CONTEXTO:\n{contexto}\n\nPERGUNTA:\n{pergunta}'`.
- Não há few-shot, chain-of-thought, templates nem "role prompting" no material. Só system, user, assistant (histórico).
- Slide e nota: o system não é barreira de segurança; defesa real fica no código.

**Saída estruturada (padrão do professor)**
- Não há `response_format` nem `json_schema` nativo em nenhum arquivo.
- Padrão: LLM gera JSON em texto, depois barreiras no código:
  1. guardar o JSON bruto;
  2. `json.loads` (sintaxe);
  3. Pydantic `BaseModel` (contrato), com `Literal[...]` para valores fechados e `Field(min_length, max_length)` para texto livre. Uso: `Modelo.model_validate_json(bruto)`;
  4. regras de negócio (efeito direto como pagamento, exclusão ou envio exige aprovação humana);
  5. ação via allowlist: `ACOES_PERMITIDAS = {'nome': funcao}`; `ACOES_PERMITIDAS[decisao.acao]`. Nunca `eval`, `exec` nem `getattr` com nome vindo do modelo.
- Exemplo de contrato (slide 5, aula 11): `class DecisaoAtendimento(BaseModel): acao: Literal['abrir_chamado','solicitar_dados','responder_faq']; prioridade: Literal['baixa','media','alta']; categoria: Literal['acesso','financeiro','produto','outro']; mensagem: str = Field(min_length=5, max_length=300)`.

**Tratamento de falhas**
- Código de aula: 429 vira `RuntimeError('Rate limit do modelo gratuito. Escolha outra opcao do catalogo...')`; 401 vira `RuntimeError` de chave; depois `resposta.raise_for_status()`; `timeout` em toda chamada.
- Resposta: `resposta.json()['choices'][0]['message']['content']`. Sempre validar antes de usar.
- Retry: só como exemplo na nota `modelos.gratuitos.e.rate.limit.md`. Backoff de 1, 2 e 4 s, máximo 3 tentativas. Se 429 persistir, trocar o ID do modelo e registrar o limite. Não está implementado no lab.
- Fallback: princípio de "trocar de modelo por configuração", sem código. Resposta vazia e erro de rede: tratar, sem deixar a UI presa.
- Erro de parse e schema: `JSONDecodeError` e `ValidationError` tratados como falha controlada, com registro e sem ação.
- Avaliação determinística do checkpoint: `assert` por substring (`'inc-7842' in texto`, etc.).

**RAG e contexto**
- Sem RAG completo (busca vetorial) no material. A técnica ensinada é seleção por relevância: IDF, dedup de frases, cobertura gulosa de termos (`relevancia.por.idf.md`, `deduplicacao.de.frases.md`).
- Referência do aluno (`lab.checkpoint.contexto.longo/atividade.ipynb`): normalização sem acento, termos `[a-z0-9]{3,}`, frase de abertura do documento, ganho mínimo de 5%.
- Estimativa de tokens didática: `len(texto) // 4`.
- Políticas de histórico (`politicas.de.historico.de.conversa.md`): janela deslizante que preserva o `system` (`podar(msgs, n)`); resumo; RAG; nova sessão. O cliente mantém a lista de `messages`, porque a API não guarda estado.
- Orçamento do checkpoint: entrada total 6.000 tokens, contexto 5.000, saída 400. Não usar `FATOS_CRITICOS` na seleção; não usar `answers` do LongBench na seleção.

**Interface**
- Terminal (Python, `input()` em loop) ou WPF/C# (view, viewmodel com `ObservableCollection`, serviço `HttpClient`). Ambos previstos no slide 09.3.
- Não há Streamlit, Gradio, FastAPI nem Flask em nenhum arquivo do material (busca por texto).

**Ambiente**
- Windows, venv, Jupyter (VS Code ou `jupyter lab`), `requirements.txt` por pasta, `%pip install -q -U requests` nas células.
- Código e notebooks rodam local. Não há menção a Colab.

---

## 3. Trechos-padrão do professor (para seguir o estilo)

Chamada HTTP com tratamento de 429 (`atividade.api.llm.openrouter.ipynb`, célula 8):
```python
def perguntar(modelo, texto):
    resposta = requests.post(
        ENDPOINT,
        headers=HEADERS,
        json={'model': modelo, 'messages': [{'role': 'user', 'content': texto}]},
        timeout=60,
    )
    if resposta.status_code == 429:
        raise RuntimeError('Rate limit do modelo gratuito. Escolha outra opcao do catalogo e tente novamente.')
    resposta.raise_for_status()
    return resposta.json()['choices'][0]['message']['content']
```

Chamada com system, user e controle de contexto (`lab.checkpoint.contexto.longo`, célula 9, resumida):
```python
mensagens = [
    {'role': 'system', 'content': SYSTEM_PROMPT},
    {'role': 'user', 'content': f'CONTEXTO:\n{contexto}\n\nPERGUNTA:\n{pergunta}'},
]
json={'model': modelo, 'messages': mensagens, 'max_tokens': MAX_TOKENS_SAIDA,
      'plugins': [{'id': 'context-compression', 'enabled': False}]}
```

Pipeline de saída estruturada (`pipeline.llm.json.schema.regras.acao.md`):
```python
bruto = chamar_llm(solicitacao)                                   # guarda o JSON bruto
try:
    decisao = DecisaoAtendimento.model_validate_json(bruto)       # parse + schema
    executar_acao(decisao)                                        # so acao permitida
except (ValidationError, KeyError) as erro:
    registrar(bruto, erro)                                        # falha controlada, sem efeito
```

Regra de ouro (slide 11): "LLM produz uma proposta em JSON. O software faz parse, valida o contrato, aplica regras e somente entao executa uma acao conhecida."

---

## 4. Critérios de avaliação, rubricas e exigências recorrentes

**Rubrica oficial do checkpoint contexto longo (`lab.enunciado.contexto.longo/TAREFA_TEAMS.md`):**
- Função de redução implementada: 2,0
- Cenário Aurora dentro do limite e cobertura local de 100%: 2,0
- Resposta Aurora aprovada: 1,5
- LongBench dentro do limite e sem uso de `answers` na seleção: 1,5
- Resposta LongBench aprovada: 1,5
- Conclusão comparativa: 1,0
- Segurança e organização: 0,5

**Regras do checkpoint 10 (não negociáveis):**
- Não alterar limites (5.000 de contexto, 6.000 de entrada total, 400 de saída).
- Não usar `FATOS_CRITICOS` dentro da função de redução.
- Não enviar o dossiê completo ao LLM.
- Não incluir a chave da API na entrega. Entregar só o notebook executado, com as duas respostas reais e avaliações.
- README (no enunciado): estratégia, perdas possíveis, custo, latência e efeito do cache KV em VRAM.

**Exigências recorrentes do professor (somadas entre aulas e enunciados):**
- Ambiente reprodutível: venv, `requirements.txt`, passo a passo.
- Chave só em variável de ambiente. `.env` fora do git. Nunca enviar chave nem dado confidencial ao serviço. Usar dados fictícios ou autorizados.
- Não fixar modelo gratuito no material; registrar ID, data de consulta e disponibilidade.
- Evidência de execução: notebook executado com saídas reais.
- Registrar tokens, tempo, limites observados, critério de avaliação e limitações.
- Tratar 429, falha de rede e mensagem vazia. Evidência de erro controlado.
- Validar a saída do LLM antes de agir (schema + allowlist). Nunca executar texto do modelo.
- Justificar a política de contexto (janela, resumo, RAG ou nova sessão).
- Checklist do aluno (`moc.ia.generativa.md`): "Valido saída do LLM com schema e allowlist antes de agir"; "Explico prompt injection e defendo no código"; "Controlo histórico e janela de contexto com política explícita".
- Aulas 08 e 09.3 pedem "Consulte o enunciado no Teams antes de enviar". O enunciado no Teams não está nesta pasta.

**Rubrica formal da GS:** não encontrada no material. Só há o enunciado recebido do usuário.

---

## 5. Enunciado GS e divergências com o material

**Exigências da GS (resumo):**
1. Integração com LLM via API (ex.: OpenRouter), com escolha e configuração do modelo.
2. Engenharia de prompts com contexto e instruções claras.
3. Saídas estruturadas (JSON) e tratamento de falhas e respostas do modelo.
4. README com problema, arquitetura, exemplos de prompts e saídas, limitações e aspectos éticos.
5. Evidências de execução (prints ou trechos de teste).

**Aderência ao material:**
- Itens 1, 2 e 3: cobertos com boa correspondência. Aulas 09.1, 09.3, 10 e 11.
- Item 4: ética (viés, alucinação, privacidade, direitos autorais, deepfake, LGPD) está nas aulas 02 e nas notas. Limitações e custo estão na aula 08.
- Item 5: o material pede notebook executado. Equivale a prints ou logs de teste.

**Divergências e pontos de atenção:**
1. Saída estruturada: o professor não ensina `response_format` nem `json_schema` nativo. Ensina Pydantic depois do parse, com allowlist. A GS pede JSON; o padrão do material atende, mas um `response_format` opcional não está no material.
2. Interface: o material só tem terminal ou WPF. A GS sugere "bot via chat" no projeto CitizenTech. Não há menção a web (Streamlit, FastAPI, Gradio). A escolha de interface é livre.
3. Stack: material é Python (com trilha WPF/C# opcional). Se o CitizenTech for outra stack, o padrão de camadas (view, viewmodel, serviço) continua válido; o código não.
4. Modelos gratuitos: instáveis (429). A GS precisa de troca de modelo por configuração e de tratamento de 429. O material exige isso.
5. Retry e fallback: só como nota conceitual, sem código de aula. Implementar com backoff de 1, 2 e 4 s, máximo 3 tentativas, e troca de modelo.
6. Temperatura: não há orientação de aula. Definir e documentar no README.
7. SDK: o material mostra `requests` e `openai` (apontando para OpenRouter). Ambos são aceitos. Escolher um e manter consistência.

---

## 6. Observações rápidas
- `avaliacoes/lab.checkpoint.analise.diabetes/` e `lab.checkpoint.contexto.longo/`: trabalho do aluno. O README do diabetes contém dados pessoais. Não copiar para o repo da GS.
- Pasta `ambiente.python/` e `dados.machine.learning/`: material de base (NumPy, pandas, pré-processamento). Pouco relevante para a GS, exceto como ambiente.
- Não há material de Aula 07.
