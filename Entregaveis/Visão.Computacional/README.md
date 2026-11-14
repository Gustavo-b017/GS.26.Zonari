# Zonari - Visão Computacional: OCR de comprovante de residência

Componente de Visão da GS CitizenTech (FIAP 2026). No cadastro do Zonari, o morador envia a **foto** de uma conta
(energia, água ou telecom); o pipeline corrige a perspectiva, identifica a empresa, lê o texto por OCR e separa o
**endereço do titular** dos demais endereços da fatura (sede, agência, central). O usuário **confirma ou corrige** e o
endereço vira lat/lng e **hexágono H3 (res. 9)**, que habilita relatos de "morador verificado".

Empresas (escolhidas pelo autor): **Enel** (energia), **Sabesp** (água e esgoto), **Claro** (telecom).
Documentos de teste 100% **sintéticos** (nomes, CPFs inválidos e números fictícios), com gabarito.

Relatório com técnicas, métricas, limitações e plano de uso no MVP: [`relatorio/relatorio.pdf`](relatorio/relatorio.pdf)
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
aponta `TESSDATA_PREFIX` para essa pasta automaticamente; nada a configurar. O executável é achado no PATH, em `TESSERACT_CMD` (caminho do `tesseract.exe`) ou na
instalação padrão do Windows (`%ProgramFiles%\Tesseract-OCR\`).

**Linux (Ubuntu/Debian)**
```bash
sudo apt-get install -y tesseract-ocr tesseract-ocr-por
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
```

**Google Colab**
```python
!apt-get install -y -qq tesseract-ocr tesseract-ocr-por
!git clone https://github.com/Gustavo-b017/GS.26.Zonari.git
%cd GS.26.Zonari/Entregaveis/Visão.Computacional
!pip install -q -r requirements.txt
```
(execute os comandos abaixo com `!python -m ...` a partir dessa pasta; ou abra o `demo.ipynb`, cuja primeira célula já faz esse setup). Em Linux/Colab sem Arial, o gerador usa DejaVu
(layout muda um pouco; as métricas do relatório foram medidas no dataset gerado no Windows).

## Uso (rodar sempre dentro de `Entregaveis/Visão.Computacional`)

```bash
# 1) Dataset sintético (45 imagens + gabarito.json; seed 42; ~15 MB, regenerável)
python -m sintetico.gerar --por-empresa 15 --saida dataset

# 2) Pipeline em uma imagem (CLI)
python -m pipeline.cli dataset/amostra/enel_00_leve.jpg --texto --salvar-corrigida corrigida.png

# 3) API + página de demonstração em http://localhost:8000
python -m uvicorn api.main:app --port 8000

# 4) Testes (21, ~10 s)
python -m pytest -q

# 5) Métricas sobre o dataset (-> resultados/metricas.json, metricas.md, exemplos/*.png) e ablação do pré-processamento
#    (a ablação leva ~6 min)
python -m avaliacao.rodar
python -m avaliacao.ablacao

# 6) Evidência etapa a etapa (-> resultados/etapas_<empresa>.png) e robustez fora da distribuição
#    (-> resultados/robustez.json/.md; ~5 min; pula variantes cuja fonte não exista no sistema)
python -m avaliacao.etapas
python -m avaliacao.robustez

# 7) Notebook demonstrativo (Jupyter/Colab): etapas com matplotlib, resultado final e H3 sobre dataset/amostra/
#    Jupyter NÃO está no requirements.txt: pip install jupyter  (e: jupyter nbconvert --to notebook --execute --inplace demo.ipynb)

# 8) Relatório (-> relatorio/relatorio.md e relatorio.pdf, com os números de resultados/)
python -m relatorio.gerar
```

Atenção: `avaliacao.rodar`, `avaliacao.ablacao`, `avaliacao.etapas`, `avaliacao.robustez` e `relatorio.gerar` **reescrevem arquivos versionados** (`resultados/*`,
tempos medidos, `relatorio/relatorio.md` e `.pdf`), então o `git status` fica sujo depois; commite ou descarte (`git checkout -- resultados relatorio`).

Versionados no git: código, `dataset/gabarito.json` (completo), `dataset/amostra/` (9 imagens), `resultados/` e o PDF.
As 45 imagens do dataset completo são ignoradas pelo git e regeneradas pelo passo 1.

## Contrato HTTP

Consumido pelo **MVP Zonari** em produção: o backend (`app/backend/zonari_api/moradia/`) chama a Visão por dentro do container em `POST /api/casa/ocr` e `POST /api/casa/confirmar` (ver §6 do relatório). A página `/` desta API é uma demonstração standalone do mesmo fluxo.


| Método e rota | Entrada | Saída |
|---|---|---|
| `POST /comprovantes/ocr` | `multipart` com `imagem` (JPG/PNG, até 10 MB); `?texto_bruto=true` opcional | `empresa`, `tipo_documento`, `confianca_empresa`, `endereco_titular{logradouro,numero,complemento,bairro,cidade,uf,cep}`, `confianca_endereco`, `erros_validacao[]`, `cep_consistente` (CEP bate com o logradouro na tabela), `candidatos[]`, `conf_ocr_media`, `perspectiva{corrigida,metodo,cantos,deskew_graus}`, `imagem_corrigida_base64`, `revisao_reforcada` (confiança < 0,70 ou campo obrigatório vazio, bairro incluso), `aviso` (diz qual campo/motivo), `texto_bruto` (só com `?texto_bruto=true`). Erros: 413 (> 10 MB ou > 25 megapixels), 422 (não é imagem) |
| `POST /comprovantes/confirmar` | JSON com o endereço confirmado/corrigido + `origem` (`ocr_confirmado`, `ocr_corrigido`, `digitado`) | `endereco` normalizado, `origem`, `lat`, `lng`, `h3_index`, `h3_resolucao`, `hexagono[]`, `geocodificacao{fonte,nivel}`, `morador_verificavel`. Erros **422** `{codigo, erros[]}`: `endereco_invalido` (formato de CEP/UF/número) ou `endereco_nao_localizado` (fora da tabela, CEP sem logradouro semelhante, ou cidade/UF diferentes de São Paulo/SP) |
| `GET /health` | - | `{"status":"ok"}` |

Documentação interativa em `/docs`. A imagem nunca é persistida. No MVP, a confirmação grava na tabela `casas` o `h3`, `lat`, `lng` e `origem` (ver §6 do relatório).

## LGPD, IA responsável, acessibilidade

- Minimização: a imagem é decodificada em memória e descartada; nada vai a disco ou a log. No MVP, o que fica gravado é o hexágono (com lat/lng) e a origem, não o endereço completo nem o documento.
- Humano no circuito: o OCR **sugere**; só `/comprovantes/confirmar` produz um hexágono, e só com endereço validado pelo usuário.
- Sem rede por padrão: geocodificação usa tabela local de 42 logradouros; fora dela o endereço é recusado (`endereco_nao_localizado`, 422), mesmo digitado à mão. Em produção, ative o geocodificador (Nominatim ou serviço pago com CEP). O fallback Nominatim (`ZONARI_NOMINATIM=1`) envia só logradouro, número, cidade e UF, com User-Agent genérico `zonari-gs-ocr`.
- Página de demonstração: rótulos associados, foco visível, navegação por teclado, região `aria-live` e contraste AA.

## Limitações conhecidas

Veja a seção de limitações do relatório: dataset sintético (layouts controlados), tabela com 42 logradouros (sem `ZONARI_NOMINATIM=1`, endereços fora dela são recusados na confirmação), geocodificação em
nível de rua, OCR sensível a foto muito borrada/cortada, 1 layout por empresa (3 layouts no total).

## Entrega
- Enviar: link público do repositório (raiz) + `relatorio/relatorio.pdf` (regerar: `python -m relatorio.gerar` aqui dentro).
- Onde: portal da disciplina (FIAP). Prazo: 19/11/2026 23h55. Mapa de status por pasta e fluxo: README raiz, seção "Gestão de entregas".
- Pacote: `python scripts/preparar_entrega.py Visão.Computacional` (na raiz do repo) monta o pacote em `Pre.Entrega/Visão.Computacional/` e recusa se faltar artefato.
- Pendências: o MVP ainda não usa `origem` no score dos relatos (ver §6 do relatório); limitações medidas na seção anterior.
