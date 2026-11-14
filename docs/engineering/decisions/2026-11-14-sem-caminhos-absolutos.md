# Sem caminhos absolutos de máquina

[DECIDIDO 2026-11-14]

**Decisão.** O projeto roda em qualquer máquina após clonar. Nenhum código, script, config ou doc de uso depende de caminho absoluto (letra de drive, pasta de usuário do Windows ou do Linux/macOS, pasta de dados de aplicativo).

**Regras.**
- Python: caminho relativo ao próprio arquivo (`Path(__file__).resolve().parent / ...`); nunca depende do cwd.
- Recurso externo: PATH ou variável de ambiente, com mensagem clara se faltar. Tesseract: PATH, `TESSERACT_CMD` ou `%ProgramFiles%\Tesseract-OCR`. Modelos oficiais da aula (fora do repo): argumento ou `ZONARI_MODELO_ASSESSMENT` / `ZONARI_MODELO_ONEPAGER`. Fontes do PDF: pasta de fontes do Windows via `WINDIR`, ou DejaVu/Liberation no Linux.
- Docs de uso: caminho relativo à raiz do repo ou à pasta.
- Material de aula é citado só pelo caminho relativo ao acervo (`05_FIAP/...`), sem o drive.

**Enforcement.** O primeiro passo do job de testes em `.github/workflows/mvp.yml` roda `git grep -nIE` e falha se achar caminho absoluto nos arquivos versionados. Ficam fora `docs/oficial` e `docs/reunioes` (registro histórico) e o próprio `mvp.yml` (contém o padrão).

**Onde está.** `.github/workflows/mvp.yml`; `Entregaveis/Visão.Computacional/pipeline/ocr.py`; `Entregaveis/RPA/analise/{assessment/preencher.py,business_case/gerar.py}`; `Entregaveis/*/relatorio/gerar.py` (fontes).
