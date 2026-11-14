# Evidência: OCR real dentro do container (13/11/2026)

Fecha a pendência "OCR real no container" (arquivo removido de `docs/engineering/pending/`; o resultado vive só nesta evidência).

Ambiente: Docker Desktop local. Nada foi criado no Azure nem no Supabase.
A imagem foi construída do working tree atual, não baixada do GHCR.

## 1. Build da imagem

```
docker build -f app/Dockerfile -t zonari-local:ocr-check .
```

Resultado: build concluído, exit 0, imagem `19006d92d6fe` (905 MB).

## 2. Tesseract e idioma dentro da imagem

```
docker run --rm --entrypoint sh zonari-local:ocr-check -c 'which tesseract; tesseract --list-langs'
```

Saída: `/usr/bin/tesseract`; `List of available languages in "/app/visao/tessdata/" (1): por`.

## 3. Pytest da API de moradia dentro do container, com OCR real

Os testes não entram na imagem (`.dockerignore` exclui `app/backend/tests`), então `tests/` e a amostra foram montados em modo somente leitura no mesmo caminho que o teste espera.

```
docker run --rm -e ZONARI_AMBIENTE=dev -e DATABASE_URL=sqlite:////tmp/t.db \
  -v <repo>/app/backend/tests:/app/backend/tests:ro \
  -v <repo>/Entregaveis/Visão.Computacional/dataset/amostra:/Entregaveis/Visão.Computacional/dataset/amostra:ro \
  zonari-local:ocr-check sh -c "cd /app/backend && python -m pytest tests/moradia/test_api.py -v -rs -p no:cacheprovider"
```

Resultado: `18 passed` em 6,41 s, sem skip. Inclui `test_ocr_real_com_amostra PASSED`.

## 4. POST /api/casa/ocr no container (3 amostras)

Container iniciado com `ZONARI_AMBIENTE=dev` e `DATABASE_URL=sqlite:////tmp/zonari.db`. Health: `GET /api/health` = 200.

| Amostra | Empresa | Endereço do titular extraído | Confiança | Gabarito bate |
|---|---|---|---|---|
| enel_00_leve | enel | Rua Loefgren, 233, CEP 04040-030 | 0,89 | sim (logradouro, número, CEP) |
| claro_00_leve | claro | Alameda Jauaperi, 1817, CEP 04523-013 | 0,91 | sim |
| sabesp_00_leve | sabesp | Rua Harmonia, 366, CEP 05435-000 | 0,92 | sim |

Em todas: `imagem_corrigida_base64` presente, `texto_bruto` ausente, `revisao_reforcada = false`.

## Limites desta evidência

- Não foi validada a imagem publicada no GHCR nem o App Service em produção; só a imagem construída localmente do mesmo `app/Dockerfile`.
- Apenas as 3 amostras leve da pasta `amostra/` foram chamadas via HTTP; os testes da suíte cobrem o restante.
- Container e imagem de teste foram removidos/mantidos localmente; nenhum dado foi enviado a serviço externo.
