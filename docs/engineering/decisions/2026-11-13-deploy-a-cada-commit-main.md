# Deploy a cada commit na main

[DECIDIDO 2026-11-13]

**Contexto.** O enunciado da disciplina de DevOps pede CI/CD com deploy a cada push na `main` (critério "CI/CD": workflow com 3 jobs encadeados, a cada push na main). O workflow já faz isso desde 11/11/2026 (ver `2026-11-11-deploy-ghcr-app-service-b1.md`). Em 13/11/2026 a pergunta era se manter o deploy a cada commit ou pausá-lo.

**Decisão.**
- Todo push na `main` roda testes (backend e frontend), publica a imagem no GHCR, faz o deploy no Azure App Service e o health check em `/api/health`. Sem passo manual.
- `ZONARI_DEPLOY_ATIVO` é o kill switch: com `false`, o job de deploy é pulado e a imagem continua sendo publicada. Hoje está `true`.
- O workflow `.github/workflows/mvp.yml` não muda por causa desta decisão.

**Por quê.** Atende o critério do enunciado sem trabalho extra, e o kill switch permite pausar o deploy sem tocar no código. A rastreabilidade vem da tag `sha` na imagem (rollback por commit).

**Consequência.** Cada commit na `main` vai ao ar em produção (custo: cobrança do App Service já existente, sem custo extra por deploy). Commit quebrado que passe nos testes vai ao ar; por isso a regra de "build e testes verdes" vale para a `main`.

**Onde está no código e na documentação.**
- `.github/workflows/mvp.yml`: job `deploy` (condição `vars.ZONARI_DEPLOY_ATIVO == 'true'`, só em push na `main`).
- `app/DEPLOY.md`: seções 3.4 (variável) e 4.4 (encadeamento).
- `Entregaveis/DevOps/relatorio/modelo.md`: seção 4 (deploy a cada commit) e seção 5 (jobs).
