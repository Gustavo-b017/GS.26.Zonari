# Dados da SSP completos na semente do app

Status: aberto · levantado em 2026-11-11

**O que é.**
- O portal da SSP estava fora do ar em 2026-11-11. A semente do app (`app/backend/seed/hexagonos.csv`, 978 hexágonos + cabeçalho, janela de 12 meses) veio da amostra do pipeline.
- `app/CONTRATO.md:75`: "trocar pela execução real (`ZONARI_FONTE=ssp`) assim que voltar".

**Por que importa.** Com a amostra, os scores e níveis do app não refletem a base real de BOs de São Paulo.

**Em jogo.** Nada de produto a decidir; é só reexecutar a cadeia com a fonte real. Se a SSP continuar fora, o app segue com a amostra.

**Caminho provável.** Rodar o pipeline com `ZONARI_FONTE=ssp`, conferir a gold e substituir a semente.

**Como fechar.**
1. `cd Entregaveis/Dados && PYTHONUTF8=1 ZONARI_FONTE=ssp ZONARI_SSP_ANOS=2025,2026 .venv/Scripts/python -m zonari_dados`
2. Copiar `Entregaveis/Dados/data/exportacao/app/hexagonos.csv` para `app/backend/seed/hexagonos.csv`.
3. [x] Feito 2026-11-13: `docs/dicionario_gold.md` ganhou `bos_12m`, `relatos_12m` e `indice_atencao_12m` (tipos e regras conferidos com DESCRIBE de uma execução amostra; descrições em `relatorio/descricoes.py`). Pendente na execução ssp: regerar com `relatorio/dicionario.py` para preencher exemplo e contagem reais (hoje `-`), e regerar `relatorio/relatorio.pdf` (exige `data/relatorios/qualidade.json` da execução ssp).
4. Rodar os testes do backend (`.venv/Scripts/python -m pytest -q` em `app/backend`).

**Dono.** Gustavo (pipeline de dados), que também valida o resultado como dono do produto.
