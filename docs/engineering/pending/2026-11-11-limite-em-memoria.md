# Limitador de tentativas em memória

Status: aberto · levantado em 2026-11-11

**O que é.** `app/backend/zonari_api/compartilhado/limite.py:9` guarda as janelas de tentativas em memória do processo; `:14` limita a 50 mil chaves. Hoje o container roda um processo uvicorn (`app/Dockerfile:45`, sem `--workers`).

**Por que importa.** Com mais de uma instância ou worker, cada uma tem seu próprio contador: o limite de login e de registro vira múltiplo do valor configurado, e o limite por IP deixa de ser único.

**Em jogo.** Redis (estado compartilhado, mais uma dependência) ou limite no gateway do Azure (sem código, depende do gateway). A escolha depende de quantas instâncias o dono quer.

**Caminho provável.** Manter em memória enquanto houver uma instância; migrar ao escalar horizontalmente.

**Como fechar.** Quando houver mais de uma instância ou worker: escolher Redis ou gateway, trocar `checar`/`registrar` mantendo a mesma interface, e testar o limite com duas instâncias.

**Dono.** Equipe de backend, com decisão de escala do dono do produto.
