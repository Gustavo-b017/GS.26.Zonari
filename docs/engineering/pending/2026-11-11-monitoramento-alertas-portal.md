# Monitoramento e alertas no portal Azure

Status: aberto · levantado em 2026-11-11

**O que é.**
- O Application Insights `appi-zonari` existe, em East US (`app/DEPLOY.md`, passo 2.4).
- Não há teste de disponibilidade apontando para `/api/health` nem regra de alerta criadas no portal. O único health check automático está no deploy: `.github/workflows/mvp.yml:107-111`, que roda só depois do deploy em `main`.
- A regra de alerta prevista é de erros do servidor (sinal Http Server Errors, maior que 5 em 5 minutos) com o grupo de ações `ag-zonari` por e-mail (`app/DEPLOY.md`, passo 2.8). Nada disso foi criado ainda.

**Por que importa.** Se o app cair fora do momento do deploy, nada avisa a equipe. Sem a regra, erros 5xx em produção só aparecem se alguém olhar os logs.

**Em jogo.**
- Teste de disponibilidade Standard: 5 minutos de intervalo, 5 locais, verificação de HTTP 200 e alerta. Tem custo próprio por execução; conferir no portal antes de criar.
- Regra de erros 5xx: custo a conferir no portal antes de criar. O Application Insights tem nível gratuito de 5 GB por mês (`app/DEPLOY.md`, seção 6).

**Caminho provável.** Criar o teste de disponibilidade e a regra de alerta com o grupo `ag-zonari`, conforme o passo 2.8 de `app/DEPLOY.md`.

**Como fechar.** Criar os dois itens no portal, confirmar que o teste aparece com HTTP 200 e que a regra está ativa com o grupo `ag-zonari`. Depois, apagar este arquivo e atualizar o índice de `pending/`. Para a disciplina de DevOps, o print do Application Insights e da regra vão para o PDF (`app/DEPLOY.md`, seção 6).

**Dono.** Dono do produto (conta Azure e repositório).
