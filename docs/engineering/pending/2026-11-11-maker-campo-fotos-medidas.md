# Maker Lab: medir o totem com trena

Status: parcialmente resolvido (fotos feitas em 2026-11-12) · levantado em 2026-11-11

**O que é.**
- Fotos de campo: feitas (5 em `Entregaveis/Maker.Lab/campo/`: `ponto_longe`, `folha_rotas`, `fixacao_totem`, `escala_lata`, `adesivo_arrancado`). O PDF não tem mais "FOTO PENDENTE" de campo.
- Medidas: estimadas por foto (`TOTEM_L` 240, `TOTEM_P` 90, `TOTEM_A` 2.400 mm em `cad/parametros.py`). Profundidade com lata de 473 ml como escala (confiança média-alta); largura pela folha da SPTrans e piso tátil (confiança média-baixa); altura 2,3-2,5 m por foto (dono: "no máximo 2,5 m"). Espessura da parede (2 mm) é PADRAO.
- Falta trena: **largura (prioridade)**, depois profundidade e altura.

**Por que importa.** O sanduíche de chapas cobre largura de 220 a 260 mm e profundidade de 80 a 100 mm; fora disso o CAD falha. O diagnóstico exige croqui com medidas reais.

**Em jogo.** Nota do diagnóstico e encaixe das barras M6 (4 por unidade, a ±140 mm do eixo).

**Caminho provável.** Uma ida ao totem com trena (ou pedir a medida a quem esteja lá).

**Como fechar.** Trocar `TOTEM_L/P/A` em `parametros.py`, rodar `python gerar.py` em `cad/` e depois em `relatorio/`, tirar o "ESTIMATIVA" das medidas em `textos/diagnostico.md` e apagar este arquivo.

**Dono.** Gustavo.
