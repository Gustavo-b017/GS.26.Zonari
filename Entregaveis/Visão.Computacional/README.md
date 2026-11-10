# Zonari - Visão Computacional: OCR de comprovante de residência

Componente de Visão da GS CitizenTech (FIAP 2026). No cadastro do Zonari, o morador envia a **foto** de uma conta
(energia, água ou telecom); o pipeline corrige a perspectiva, identifica a empresa, lê o texto por OCR e separa o
**endereço do titular** dos demais endereços da fatura (sede, agência, central). O usuário **confirma ou corrige** e o
endereço vira lat/lng e **hexágono H3 (res. 9)**, que habilita relatos de "morador verificado".

Empresas (escolhidas pelo grupo): **Enel** (energia), **Sabesp** (água e esgoto), **Claro** (telecom).
Documentos de teste 100% **sintéticos** (nomes, CPFs inválidos e números fictícios), com gabarito.

Relatório com técnicas, métricas, limitações e uso no MVP: [`relatorio/relatorio.pdf`](relatorio/relatorio.pdf)
(fonte: [`relatorio/relatorio.md`](relatorio/relatorio.md)). Métricas brutas: [`resultados/`](resultados/).

## Pipeline

```
foto -> detecção dos 4 cantos (Canny/contornos/approxPolyDP) -> warpPerspective (A4)
     -> cinza -> deskew -> normalização de iluminação + mediana -> Tesseract (por, image_to_data)
     -> classifica empresa (palavras-chave, tolerante a erro de OCR)
     -> candidatos de endereço + âncoras (positivas por empresa x negativas sede/agência/central)
     -> validação (CEP/UF/número) -> [usuário confirma/corrige] -> tabela de logradouros -> lat/lng -> H3
```

## Instalação

Requer Python 3.11+ e o **Tesseract** com o idioma português (`por`).

**Windows**
```powershell
winget install --id UB-Mannheim.TesseractOCR -e
cd Entregaveis/Visão.Computacional
python -m venv .venv ; .venv\Scripts\activate
pip install -r requirements.txt
```
O instalador do Windows traz só `eng`. O repositório já inclui `tessdata/por.traineddata` (tessdata_fast) e o código
aponta `TESSDATA_PREFIX` para essa pasta automaticamente; nada a configurar. O executável é achado em
`C:\Program Files\Tesseract-OCR\` mesmo fora do PATH.

**Linux (Ubuntu/Debian)**
```bash
sudo apt-get install -y tesseract-ocr tesseract-ocr-por
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
```

**Google Colab**
```python
!apt-get install -y -qq tesseract-ocr tesseract-ocr-por
!git clone <url-do-repo> && cd <repo>/Entregaveis/Visão.Computacional && pip install -q -r requirements.txt
```
(execute os comandos abaixo com `!python -m ...` a partir dessa pasta). Em Linux/Colab sem Arial, o gerador usa DejaVu
(layout muda um pouco; as métricas do relatório foram medidas no dataset gerado no Windows).

## Uso (rodar sempre dentro de `Entregaveis/Visão.Computacional`)

```bash
# 1) Dataset sintético (45 imagens + gabarito.json; seed 42; ~15 MB, regenerável)
python -m sintetico.gerar --por-empresa 15 --saida dataset

# 2) Pipeline em uma imagem (CLI)
python -m pipeline.cli dataset/amostra/enel_00_leve.jpg --texto --salvar-corrigida corrigida.png

# 3) API + página de demonstração em http://localhost:8000
python -m uvicorn api.main:app --port 8000

# 4) Testes (15, ~10 s)
python -m pytest -q

# 5) Métricas sobre o dataset (-> resultados/metricas.json, metricas.md, exemplos/*.png) e ablação do pré-processamento
python -m avaliacao.rodar
python -m avaliacao.ablacao

# 6) Relatório (-> relatorio/relatorio.md e relatorio.pdf, com os números de resultados/)
python -m relatorio.gerar
```

Versionados no git: código, `dataset/gabarito.json` (completo), `dataset/amostra/` (9 imagens), `resultados/` e o PDF.
As 45 imagens do dataset completo são ignoradas pelo git e regeneradas pelo passo 1.

## Contrato HTTP (consumido pelo MVP)

| Método e rota | Entrada | Saída |
|---|---|---|
| `POST /comprovantes/ocr` | `multipart` com `imagem` (JPG/PNG, até 10 MB); `?texto_bruto=true` opcional | `empresa`, `tipo_documento`, `confianca_empresa`, `endereco_titular{logradouro,numero,complemento,bairro,cidade,uf,cep}`, `confianca_endereco`, `erros_validacao[]`, `candidatos[]`, `perspectiva{}`, `imagem_corrigida_base64` |
| `POST /comprovantes/confirmar` | JSON com o endereço confirmado/corrigido + `origem` (`ocr_confirmado`, `ocr_corrigido`, `manual`) | `endereco` normalizado, `lat`, `lng`, `h3_index`, `h3_resolucao`, `hexagono[]`, `geocodificacao{fonte,nivel}`; **422** com `codigo` e `erros[]` se inválido ou não localizado |
| `GET /health` | - | `{"status":"ok"}` |

Documentação interativa em `/docs`. O MVP (React + Supabase) grava só `h3_index` e `origem`; a imagem nunca é persistida.

## LGPD, IA responsável, acessibilidade

- Minimização: a imagem é decodificada em memória e descartada; nada vai a disco ou a log. O MVP guarda o hexágono, não o endereço completo nem o documento.
- Humano no circuito: o OCR **sugere**; só `/comprovantes/confirmar` produz um hexágono, e só com endereço validado pelo usuário.
- Sem rede por padrão: geocodificação usa tabela local. O fallback Nominatim (`ZONARI_NOMINATIM=1`) envia só logradouro, número, cidade e UF, com User-Agent genérico `zonari-gs-ocr`.
- Página de demonstração: rótulos associados, foco visível, navegação por teclado, região `aria-live` e contraste AA.

## Limitações conhecidas

Veja a seção de limitações do relatório: dataset sintético (layouts controlados), tabela com ~40 logradouros, geocodificação em
nível de rua, OCR sensível a foto muito borrada/cortada, 3 layouts por empresa.
