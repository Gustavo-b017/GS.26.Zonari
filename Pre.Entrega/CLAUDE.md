# Pre.Entrega

Pacotes prontos para o dono revisar e enviar: só o que vai ao professor (PDF, zip) e `ENTREGA.md` (o que enviar, onde, prazo, links, checklist). Sem código nem fonte; a fonte vive em `Entregaveis/<Disciplina>/` e nunca muda de lugar.

- Gerar: `python scripts/preparar_entrega.py <Disciplina>` na raiz. Sobrescreve o pacote; recusa se faltar artefato obrigatório (RPA sem prints/vídeo, BI sem vídeo...).
- Não editar à mão: mudou a fonte, rode o script de novo.
- Quem move: o dono, para `Entregue/` depois de enviar. Agentes só geram aqui.
