# Pre.Entrega

Pacotes prontos para o dono compactar e enviar: `<Disciplina>/` contém SÓ o que a professora corrige, arquivos soltos (sem zip, sem `.md`, sem duplicata). Sem código nem fonte; a fonte vive em `Entregaveis/<Disciplina>/` e nunca muda de lugar. Checklist, prazo, onde enviar, links e bloco FALTA ficam em `docs/entregas/<Disciplina>.md` (versionado, gerado junto).

- Gerar: `python scripts/preparar_entrega.py <Disciplina>` na raiz. Recria a subpasta limpa; recusa se faltar artefato obrigatório (RPA sem prints/vídeo, BI sem vídeo...). Imprime o caminho do pacote e do doc.
- RPA: o script roda `Entregaveis/RPA/empacotar.py` e extrai o zip dele solto em `Pre.Entrega/RPA/` (mesma estrutura interna; o zip em si não fica aqui).
- `--parcial`: gera mesmo com obrigatório ausente e põe o bloco "FALTA ANTES DE ENVIAR" no topo do doc em `docs/entregas/`; só para revisão.
- `--reenvio`: permite gerar a pasta mesmo com `Entregue/<Disciplina>` existente (ex.: RPA reenviado com vídeo novo); nunca toca em `Entregue/`. Sem a flag a guarda recusa.
- Não editar à mão: mudou a fonte, rode o script de novo.
- Quem move: o dono, para `Entregue/` depois de enviar. Agentes só geram aqui.
