# Pre.Entrega

Pacotes prontos para o dono revisar e enviar: só o que vai ao professor (PDF, zip) e `ENTREGA.md`; exceção: `RPA/` (flag `sem_md` em `scripts/preparar_entrega.py`) sai sem `.md`, só com `RPA_Zonari_RM553076.zip` (o que se envia no Teams) e o `relatorio.pdf` solto (o mesmo PDF de dentro do zip, só para conferência) (o que enviar, onde, prazo, links, checklist). Sem código nem fonte; a fonte vive em `Entregaveis/<Disciplina>/` e nunca muda de lugar.

- Gerar: `python scripts/preparar_entrega.py <Disciplina>` na raiz. Sobrescreve o pacote; recusa se faltar artefato obrigatório (RPA sem prints/vídeo, BI sem vídeo...).
- `--parcial`: gera o pacote mesmo com obrigatório ausente e põe o bloco "FALTA ANTES DE ENVIAR" no topo do `ENTREGA.md`; só para revisão, rodar sem a flag antes de enviar.
- Não editar à mão: mudou a fonte, rode o script de novo.
- Quem move: o dono, para `Entregue/` depois de enviar. Agentes só geram aqui.
