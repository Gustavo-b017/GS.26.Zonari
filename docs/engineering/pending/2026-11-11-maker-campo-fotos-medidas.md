# Maker Lab: fotos de campo e medidas do ponto

Status: aberto · levantado em 2026-11-11

**O que é.**
- Faltam as 3 fotos de campo de dia (ponto de longe, placa de perto, fixação) em `Entregaveis/Maker.Lab/campo/` (nomes em `campo/LEIA-ME.md`).
- `Entregaveis/Maker.Lab/cad/parametros.py` usa valores PADRAO em `PLACA_L`, `PLACA_A`, `PLACA_E`, `POSTE_CIRC` e `ALTURA_INSTALACAO` (estimativas; as medidas da placa SPTrans não são públicas, `pesquisa/dimensoes.md`).
- O PDF mostra "FOTO PENDENTE" nas seções 3 (diagnóstico) e as medidas aparecem como "medida de campo pendente" em `textos/diagnostico.md`.

**Por que importa.** O diagnóstico vale 2,0 pontos e exige fotos no local e medidas em croqui. Sem as medidas, abraçadeira e calço são dimensionados para um poste estimado.

**Em jogo.** Nota do diagnóstico e ajuste real da abraçadeira.

**Caminho provável.** Uma ida ao ponto, de dia, com trena e fita métrica.

**Como fechar.** Soltar as 3 fotos, anotar as medidas e trocar os valores em `parametros.py`; rodar `python gerar.py` em `cad/` e depois em `relatorio/`; apagar o aviso de medida pendente em `textos/diagnostico.md`.

**Dono.** Gustavo.
