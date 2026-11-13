# DevOps (entrega de Secure DevOps Tools & Cloud Computing, "CitizenTech no Ar")

Pasta da disciplina de DevOps: só o PDF de entrega e as evidências. O que ele descreve (deploy, CI/CD, segurança, monitoramento) mora em `.github/workflows/mvp.yml`, `app/Dockerfile` e `app/DEPLOY.md`.

## Mapa
- `Prints/`: evidências do portal Azure e do GitHub, usadas pelo PDF. `Azure.Alerta.Regra.5xx.v1.png` é subconjunto da v2 e não entra no PDF.
- `relatorio/`: `modelo.md` (texto), `gerar.py` (fpdf2, identidade da equipe no topo), `diagrama.py` (matplotlib: `arquitetura.png` e `cicd.png`), `requirements.txt`, `relatorio.pdf` (gerado).

## Regerar o PDF
Em `Entregaveis/DevOps/relatorio`: `pip install -r requirements.txt`, `python diagrama.py` (só se mudou a arquitetura) e `python gerar.py`. Print ausente vira aviso vermelho "PRINT PENDENTE" no PDF.

## O que quebra
- Os números do `modelo.md` (custo US$ 12,41, regras de alerta, 60 execuções) são manuais: mudou a infraestrutura, atualizar o texto e `app/DEPLOY.md` (seções 2.8 e 6).
- Preço do teste Standard do Application Insights não foi confirmado (a página oficial não mostrou valor); o PDF diz isso.
- Prints mostram um e-mail pessoal parcial (grupo de ações) e um OTP já expirado (`Azure.Alerta.Email.Teste.png`); nenhum segredo de produção aparece.
- Apagar o `rg-zonari` após a correção encerra o app: a URL do PDF deixa de responder.
