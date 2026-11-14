# Limitador de tentativas em memória enquanto houver uma instância

[DECIDIDO 2026-11-13]

**Contexto.** O limitador de tentativas (login, registro, aviso de IA e similares) guarda as janelas em um dicionário do processo. Com mais de uma instância ou worker, cada um teria o próprio contador. Hoje o container sobe um único uvicorn, sem `--workers`.

**Decisão.**
- O limitador continua em memória do processo enquanto houver uma única instância.
- Só se migra ao escalar horizontalmente: Redis (estado compartilhado) ou limite no gateway do Azure. A escolha fica para quando houver a 2ª instância.

**Por quê.** Redis é mais uma dependência paga e operável para um MVP com uma instância. Um limite por processo basta para o risco atual.

**Consequência.** Com 2 ou mais instâncias ou workers, o limite de cada endpoint vira múltiplo do valor configurado. Isso não é aceito em produção escalada: a migração é obrigatória antes de escalar.

**Onde está no código e na documentação.**
- `app/backend/zonari_api/compartilhado/limite.py`: `checar`/`registrar`, com `ponytail:` no topo apontando o caminho de upgrade.
- `app/backend/CLAUDE.md`: seção de limite de taxa, com a ressalva.
- `app/Dockerfile`: uvicorn sem `--workers`.
