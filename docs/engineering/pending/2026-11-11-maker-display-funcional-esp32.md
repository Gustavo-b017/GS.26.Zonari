# Maker Lab: display funcional com ESP32 e Olho Vivo (opcional)

Status: aberto · levantado em 2026-11-11

**O que é.**
- O protótipo mostra a tela gravada a laser (`fabricacao/laser/painel_frontal_tela`); não há firmware.
- O fluxo ESP32, Olho Vivo e e-ink está só descrito em `Entregaveis/Maker.Lab/pesquisa/olho_vivo.md` (não testado; HTTPS, cookie de sessão, limites e termos de uso da API não confirmados).
- Os números de `textos/energia.md` são estimativas, sem medição em bancada.

**Por que importa.** Não vale ponto na rubrica; mostra o funcionamento e permite medir o consumo real.

**Em jogo.** Tempo até 19/11; custo do e-ink (maior item do CAPEX, `textos/capex.md`).

**Caminho provável.** Só se sobrar tempo: ESP32 e e-ink de bancada, token em `secrets.h` fora do git, fallback "sem dados" com a hora da última atualização.

**Como fechar.** Gravar o firmware, medir a corrente média (sono, atualização, LED) e atualizar `energia.md` e o CLAUDE.md da pasta; ou decidir descartar e remover este arquivo.

**Dono.** Gustavo.
