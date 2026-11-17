# Maker Lab: imprimir a peça única da maquete e fotografar

Status: resolvido pela decisão de 2026-11-17 (falta só o envio do STL e do PDF) · levantado em 2026-11-11 · revisado em 2026-11-17

**O que é.**
- [DECIDIDO 2026-11-16] A única peça fabricada é `Entregaveis/Maker.Lab/fabricacao/maquete/maquete_completa.stl`, impressa em 3D (totem encurtado com todo o redesign fundido; ~2 h 47 min, ~39 g, com suporte; estimativa). Kit, chapas a laser, teste de encaixe e arquivos em tamanho real são arquivos de fabricação para reprodução, não fabricados.
- Falta: imprimir a peça e fotografá-la em `campo/prototipo/maquete_completa.jpg` (obrigatória; `no_totem.jpg` opcional). Sem a foto, o PDF mostra "FOTO PENDENTE" na seção 6 e o empacotamento recusa.

**Por que importa.** Peças fabricadas valem 3,0 pontos; a atividade aceita um só processo (impressão 3D ou laser) e basta ao menos uma peça fabricada, com arquivos e fotos.

**Em jogo.** Prazo: entrega em 19/11/2026, 23h55. Risco: detalhes de 0,8 mm dependem da impressora.

**Como fechar.** Imprimir `maquete_completa.stl`, fotografar, soltar a foto e regerar o PDF.

**Dono.** Gustavo.

**[DECIDIDO 2026-11-17] Resolvido.** O professor imprime a maquete para a turma: o aluno só envia `maquete_completa.stl`, que `scripts/preparar_entrega.py Maker.Lab` copia para `Pre.Entrega/Maker.Lab/`. Impressão e foto (`campo/prototipo/maquete_completa.jpg`) deixaram de ser obrigatórias; sem foto, o PDF usa os prints do protótipo virtual (seção 6.1), publicado em https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net/v/maquete-6ebb00a0/ (público, sem login; link no PDF e no `ENTREGA.md`). O trecho "Falta: imprimir..." acima é histórico. Resta ao dono: enviar STL + PDF (+ HTML) no portal até 19/11 23h55.
