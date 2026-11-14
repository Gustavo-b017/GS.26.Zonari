# Visão Computacional (GS CitizenTech, disciplina 4)

Pipeline Python de OCR de comprovante de residência (Enel, Sabesp, Claro): foto de celular -> empresa + endereço do
titular -> lat/lng -> H3 res. 9. Enunciado: `docs/oficial/desafio-gs-citizentech.md` §4.4. Briefing da aula: `_material-aula.md`.
Uso/instalação: `README.md`. Resultado e números: `relatorio/relatorio.pdf`, `resultados/`.
Rodar tudo de DENTRO desta pasta (imports absolutos `pipeline`, `geo`, `sintetico`, `api`, `avaliacao`).

## Mapa (fluxo de dados)

`sintetico/` (gerador PIL: `dados` -> `layouts` -> `foto` (distorção) -> `gerar` => `dataset/*.jpg` + `gabarito.json`)
`pipeline/`: `perspectiva` (cantos + warp A4 1240x1754) -> `preprocessamento` (deskew, iluminação, mediana) -> `ocr` (Tesseract `por`, linhas/colunas) ->
`classificar` (empresa) -> `extrair` (candidatos + score + `parse_endereco`) -> `validar` (formato); `executar.processar()` orquestra; `cli`.
`geo/`: `logradouros` (tabela curada de 42, compartilhada com o gerador) -> `geocodificar` (tabela, fallback Nominatim opcional) -> H3.
`api/`: `main.py` (FastAPI: `/comprovantes/ocr`, `/comprovantes/confirmar`, `/health`) + `static/index.html` (demo).
`avaliacao/`: `rodar` (métricas vs gabarito), `ablacao`, `metricas` (CER, IoU), `etapas` (figura etapa a etapa -> `resultados/etapas_<empresa>.png`, reutiliza `perspectiva.mascaras` + `processar()["intermediarios"]`), `robustez` (regera faturas fora da distribuição com o gerador parametrizado por monkeypatch temporário -> `resultados/robustez.*`). `relatorio/`: `modelo.md` + `gerar.py` -> `relatorio.md`/`.pdf`; **NOME/RM/link do repo ficam nas constantes no topo de `relatorio/gerar.py`**. `demo.ipynb`: demo Jupyter/Colab (salvo com saídas; reexecutar com `jupyter nbconvert --to notebook --execute --inplace demo.ipynb`).
`tests/`: pytest (extração com texto fixo, perspectiva, ponta a ponta em 3 imagens geradas na hora, API, CLI, etapas/robustez).

## Regras não óbvias (o que quebra se mexer errado)

- **Sem coordenadas fixas**: cantos vêm de 3 métodos (cor de fundo Lab, Canny, Otsu); vence o maior quad válido com proporção A4. Mexer em `_razao_a4`/limiares muda a taxa de acerto.
- **CLAHE e binarização pioram o OCR** neste dataset (ver `resultados/ablacao.md`); padrão = `iluminacao+mediana` (`preprocessamento.PADRAO`).
- Cabeçalho com texto claro sobre fundo colorido some no OCR da página: a faixa superior é lida à parte (`cabecalho_invertido`) só para classificar a empresa.
- **Titular x outros endereços** vem do score de âncoras em `extrair.py` (`ANCORAS` positivas por empresa, `NEGATIVAS` sede/agência/central/CNPJ...). Layout novo = ajustar âncoras, não regex.
- `ocr.CONF_MIN_LINHA` e `_segmentos` (vão horizontal) evitam colar colunas vizinhas na mesma linha.
- Se o melhor candidato é inválido, `executar` relê com `--psm 6` e fica com o de menos erros.
- `geo/logradouros.py` é usado pelo gerador E pelo geocodificador: o gabarito H3 nasce dessa tabela. Trocar uma coordenada exige regerar dataset e métricas.
- `buscar_tabela`: CEP sozinho nunca localiza; exige logradouro com similaridade >= 0,75 (>= 0,85 sem CEP) e cidade/UF = São Paulo/SP, senão `endereco_nao_localizado`. `api.main.revisao` liga `revisao_reforcada` com confiança < 0,70 ou campo obrigatório vazio.
- API não persiste imagem (LGPD): não adicionar gravação em disco/log da foto. Recusa com 413 acima de 10 MB ou 25 Mpx (dimensões lidas pelo cabeçalho com PIL antes do decode, mesmo limite do MVP). `origem` do `/confirmar`: `ocr_confirmado|ocr_corrigido|digitado` (igual ao MVP). `confirmar` é a única rota que gera hexágono (humano no circuito).
- Tesseract: `ocr.configurar()` acha o `.exe` no PATH, em `TESSERACT_CMD` ou em `%ProgramFiles%\Tesseract-OCR` e usa `tessdata/por.traineddata` do repo (o instalador só traz `eng`).
- `processar()` devolve `intermediarios` (imagem pré-processada, palavras do OCR) só para `avaliacao/etapas.py`; a API e o CLI fazem `pop` dele (senão o `json.dumps` quebra com ndarray; `tests/test_cli.py`). `robustez.parametrizado` precisa restaurar `layouts`/`comum`/`foto.NIVEIS` (testado): o dataset versionado tem de continuar byte-idêntico.
- Integração real: `app/backend/zonari_api/moradia/infra.py` importa `pipeline.executar.processar`, `pipeline.validar` e `geo.geocodificar` (caminho via `VISAO_PATH`; no container, `/app/visao`, copiado pelo `app/Dockerfile`). Mudar assinatura ou chaves de retorno desses módulos quebra `/api/casa/ocr` e `/api/casa/confirmar` do MVP (testes em `app/backend/tests/moradia/`). A casa grava `h3`, `lat`, `lng`, `origem`; a imagem não. O score do MVP lê `origem` (`ocr_confirmado`/`ocr_corrigido` = morador verificado, peso 0,12 em vez de 0,08; ver `app/backend/zonari_api/territorio/CLAUDE.md`).
- A `api/` desta pasta é a demonstração standalone; o MVP em produção usa o adaptador acima, não a `api/`.
- Limite de 300 linhas por arquivo (teto 500).

## Pendências reais

Nenhuma de integração (o peso de morador verificado está implementado no MVP). Limitações medidas e descritas no relatório (dataset sintético, 42 logradouros, nível de rua, foto cortada sem fallback de contorno).
