# DevOps (entrega de Secure DevOps Tools & Cloud Computing, "CitizenTech no Ar")

Pasta da disciplina de DevOps: só o PDF de entrega e as evidências. O que ele descreve (deploy, CI/CD, segurança, monitoramento) mora em `.github/workflows/mvp.yml`, `app/Dockerfile` e `app/DEPLOY.md`.

## Mapa
- `Prints/`: evidências do portal Azure e do GitHub, usadas pelo PDF. `Azure.Alerta.Regra.5xx.v1.png` é subconjunto da v2 e não entra no PDF.
- `relatorio/`: `modelo.md` (texto), `gerar.py` (fpdf2, identidade do trabalho no topo), `diagrama.py` (matplotlib: `arquitetura.png` e `cicd.png`), `requirements.txt`, `relatorio.pdf` (gerado).

## Regerar o PDF
Em `Entregaveis/DevOps/relatorio`: `pip install -r requirements.txt`, `python diagrama.py` (só se mudou a arquitetura) e `python gerar.py`. Print ausente vira aviso vermelho "PRINT PENDENTE" no PDF.

## O que quebra
- Os números do `modelo.md` (custo US$ 34,21, regras de alerta, 60 execuções, contagem de runs da seção 4: 38 runs de push na main, 36 verdes, até o run 43634283301 em 14/11/2026) são manuais: mudou a infraestrutura, atualizar o texto e `app/DEPLOY.md` (seções 2.8 e 6).
- Preço do teste Standard do Application Insights: US$ 0,0005 por execução (API de preços do Azure, meter "Standard Web Test Execution", eastus, consulta em 13/11/2026). Cálculo e PDF usam esse valor. Configuração (5 locais, 5 min) não relida do Azure em 13/11/2026 (az CLI ausente): o total é estimativa até conferir no portal; se intervalo, regiões ou número de locais mudarem, recalcular.
- Prints mostram um e-mail pessoal parcial (grupo de ações) e um OTP já expirado (`Azure.Alerta.Email.Teste.png`); nenhum segredo de produção aparece.
- Apagar o `rg-zonari` após a correção encerra o app: a URL do PDF deixa de responder.

## Entrega
- Enviar: `relatorio/relatorio.pdf` com links clicáveis (MVP e repositório).
- Onde: portal da disciplina (FIAP). Prazo: 19/11/2026 23h55. Mapa de status por pasta e fluxo: README raiz, seção "Gestão de entregas".
- Pacote: `python scripts/preparar_entrega.py DevOps` (na raiz do repo) monta o pacote em `Pre.Entrega/DevOps/` e recusa se faltar artefato.
- Pendências: nenhuma conhecida.
