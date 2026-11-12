# Maker Lab: altura do módulo (2,2 m) contra a leitura do display

Status: aberto · levantado em 2026-11-11

**O que é.**
- Requisito antivandalismo do projeto: base do módulo acima de 2,2 m (`cad/parametros.py`: `ALTURA_INSTALACAO`, layout vertical). É valor de projeto, não de norma.
- Leitura confortável do display ficaria em 1,20-1,50 m (ESTIMATIVA em `pesquisa/dimensoes.md`; o valor da NBR 9050:2020 não foi confirmado).
- Com a base em 2,2 m o display fica acima da altura de leitura confortável e exige olhar para cima.

**Por que importa.** O ganho de informação depende de o texto ser legível por quem espera; a altura antivandalismo pode comprometer isso.

**Em jogo.** Projeto do módulo (altura do display, tamanho da fonte), conformidade com a NBR 9050.

**Caminho provável.** Manter o módulo alto e fonte grande (mitigação atual em `textos/redesign.md`), ou dividir o módulo: display mais baixo com proteção de policarbonato e luz/espelho/painel no alto. Confirmar a faixa da NBR 9050 antes de citar.

**Como fechar.** O dono escolhe; gravar em `decisions/` e atualizar `textos/redesign.md` e o CAD se mudar.

**Dono.** Gustavo.
