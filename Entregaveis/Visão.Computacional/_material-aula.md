# Briefing — material de Visão Computacional (FIAP 4ESPR, prof. Wilians Souza)

Origem (somente leitura): `G:/Outros computadores/Platinum Notebook/Conhecimentos/05_FIAP/inteligencia.artificial/visao.computacional`
Extraído em 2026-11-09. Caminhos abaixo são relativos a essa origem.

## 0. Enunciado da GS

**Não existe enunciado da GS dentro da pasta de origem.** O enunciado oficial está no próprio repo:
`docs/oficial/desafio-gs-citizentech.md`, seção 4.4 (Applied Computer Vision). Transcrição fiel:

- **Papel no MVP:** Visão: o componente que enxerga o problema por imagens e transforma o que vê em informação.
- **Conceito:** leitura automática de comprovantes pode facilitar o cadastro no MVP. A equipe desenvolverá um componente de Visão Computacional que processe **fotografias de documentos de três empresas diferentes, escolhidas pelo grupo**, e extraia os dados de endereço para preenchimento automático.
- **Objetivo:** pipeline que identifique automaticamente o documento, corrija sua perspectiva, realize pré-processamento e extraia o endereço por OCR, **distinguindo-o dos demais endereços da fatura**. Dados validados, apresentados para confirmação ou correção e utilizados pelo MVP.
- **Entregáveis:** (1) repositório com código e pipeline funcional para **três empresas** (por ex.: Enel, Sabesp e Claro); (2) **documentos sintéticos de teste com gabarito, sem dados pessoais reais**; (3) PDF com técnicas, métricas, limitações e utilização do endereço no MVP.
- **Formato/envio:** link público do repositório + **PDF único**. Sem portal/prazo próprios no slide: vale a regra geral.
- **Pontuação (14):** Processamento 3 · Extração 4 · Integração 3 · Testes 3 · Documentação 1.

Regras gerais da GS (seção 3 do mesmo doc): entrega até **19/11/2026 23h55** no portal da disciplina; **um integrante envia** por disciplina; equipe até 5 alunos da mesma turma; **repositórios e links públicos e funcionando durante a correção** (correção em até 1 semana após o encerramento); 14 pontos por disciplina.

Princípios de engenharia do produto (seção 2, valem para todas): dados de verdade ou **simulados com geração justificada e documentada**; LGPD by design (dados pessoais minimizados, credenciais fora do código); IA responsável (manter pessoa no circuito nas decisões que afetam o cidadão, ou seja, a confirmação do usuário); reprodutível (README e requirements).

### Divergências entre o resumo do usuário e o enunciado oficial

1. **Falta no resumo:** "identifique automaticamente o documento" (detectar de qual empresa/tipo de fatura é a imagem). Precisa de etapa própria.
2. **Gabarito:** o oficial pede documentos sintéticos **com gabarito**; o resumo só diz "sem dado pessoal real". Os testes precisam comparar a extração com um gabarito.
3. **Uso no MVP:** o oficial exige que o endereço seja "utilizado pelo MVP" e que o PDF explique essa utilização. O resumo omite; é parte da pontuação de Integração (3).
4. **Três empresas "escolhidas pelo grupo":** Enel, Sabesp e Claro são exemplos ("por ex."), não obrigação.
5. **Confirmação/correção do usuário** e **PDF com técnicas, métricas, limitações** conferem com o oficial; o oficial acrescenta "utilização do endereço no MVP".
6. **Pontuação e prazo** conferem (3+4+3+3+1 = 14). Prazo 19/11/2026 23h55 vem da regra geral.

## 1. Mapa do material

Legenda: `s:` slides PDF · `p:` prática (ipynb/py/html) · `n:` nota de conceito (.md) · `i:` imagem · `v:` vídeo · `d:` dados/modelo.

| Aula / tema | Pasta | Arquivos |
|---|---|---|
| Fundamentos, OpenCV, matriz, cinza, crop | `fundamentos.imagem.digital/` | n: `opencv.fundamentos`, `imagem.como.matriz`, `coordenadas.da.imagem`, `escala.de.cinza`, `crop.e.redimensionamento` · p: `pratica.imagem.escala.cinza.ipynb` · i: `imagens/estrela.png` |
| Cores HSV e segmentação | `cores.hsv.segmentacao/` | s: `slides.espaco.cores.hsv.pdf` · p: `pratica.busca.cor.hsv.ipynb`, `pratica.busca.cor.hsv.zoom.ipynb`, `pratica.mascara.cor.hsv.ipynb`, `pratica.hsv.interativo.widgets.ipynb` (falta `bolinha.png`), `pratica.paleta.hsv.opencv.html`, `pratica.segmentacao.cor.webcam.py` · i: `imagens/busca_pessoa_mar.png`, `imagens/busca_pessoa_mar_extra.png` |
| Binarização, Otsu, ROI, componentes | `binarizacao.otsu.regiao.interesse/` | s: `slides.binarizacao.otsu.regiao.interesse.pdf` · p: `pratica.contagem.comprimidos.otsu.ipynb`, `pratica.classificacao.biscoito.area.threshold.ipynb` · i: `imagens/contagem_comprimidos.png`, `imagens/contagem_comprimidos_problema.png`, `imagens/estrela.png` |
| Morfologia | `morfologia.matematica/` | s: `slides.morfologia.matematica.mascaras.pdf` · p: `pratica.morfologia.matematica.ipynb`, `pratica.morfologia.mascara.py` · i: `imagens/exemplo_morfologia_filtros.png`, `..._extra.png` |
| Filtros espaciais e Canny | `filtros.espaciais.bordas.canny/` | s: `slides.filtros.espaciais.deteccao.bordas.canny.pdf` · p: `pratica.comparativo.filtros.canny.ipynb`, `pratica.filtro.mediana.canny.ipynb`, `pratica.filtros.bordas.completo.py`, `pratica.filtros.bordas.melhor.py` · i: `imagens/exemplo_morfologia_filtros.png` |
| Histograma, brilho, contraste, CLAHE | `histogramas.brilho.contraste/` | s: `slides.histogramas.brilho.contraste.equalizacao.pdf` · p: `pratica.ajuste.brilho.histograma.ipynb`, `pratica.brilho.contraste.equalizacao.clahe.ipynb`, `pratica.brilho.contraste.completo.py`, `pratica.brilho.contraste.leve.py` · i: `imagens/doc-escuro.png` (documento escuro, útil para testar pré-processamento de OCR) |
| Contornos e medições | `contornos.medicoes/` | s: `slides.contornos.medicoes.bounding.boxes.pdf` · p: `pratica.inspecao.biscoito.hsv.medidas.contorno.ipynb`, `pratica.mascara.contornos.medicoes.completo.py`, `..._leve.py` · i: `imagens/estrela.png` |
| Vídeo e detecção de movimento | `lab.deteccao.movimento.video/` | s: `slides.processamento.video.deteccao.movimento.pdf` · p: `aula09_full.py`, `aula09_light.py` · v: `bolinha7.mp4`, `corredor.mp4`, `bolinha-full.mp4` |
| **Perspectiva e OCR** | `perspectiva.ocr/` | s: `slides.perspectiva.ocr.receita.pdf` · p: `pratica.perspectiva.rotacao.ipynb`, `pratica.perspectiva.rotacao.nota.fiscal.py`, `pratica.ocr.tesseract.leve.ipynb`, `pratica.ocr.tesseract.leve.py`, `pratica.ocr.tesseract.completo.ipynb`, `pratica.ocr.tesseract.completo.py` · n: `ocr`, `tesseract.pytesseract`, `transformacao.de.perspectiva`, `pontos.correspondentes`, `preparo.de.imagem.para.ocr`, `pipeline.captura.ate.decisao`, `localizacao.vs.reconhecimento.de.texto`, `niveis.de.visao.baixo.medio.alto` |
| Classificador SVM | `classificador.svm/` | s: `slides.como.nasce.classificador.pdf` · p: `pratica.treinamento.classificador.svm.py` (usa `treino/rotulos.csv`, ausente) · n: `svm.linear`, `pipeline.treino.classificador.de.imagens`, `persistencia.de.modelo.joblib`, `regra.programada.vs.aprendizado.de.maquina` |
| Landmarks faciais (dlib) | `dlib.landmarks.faciais/` | s: `slides.landmarks.faciais.dlib.pdf` · p: `lab.landmarks.reconhecimento.facial/dlib_Aula.ipynb`, `Exemplo_fadiga_video.py`, `teste.py` · d: `shape_predictor_5_face_landmarks.dat`, `dlib_face_recognition_resnet_model_v1.dat` · i: `boca.png`, `landmark.png`, `lena.png` · n: `landmarks.faciais`, `shape.predictor.dlib` |
| Detecção facial (Haar, HOG, MediaPipe, EAR) | `deteccao.facial.haar.hog.mediapipe/` | só notas: `haar.cascade`, `dlib.e.hog`, `mediapipe.landmarks`, `eye.aspect.ratio` (sem slides nesta pasta) |
| Transformada de Hough | `avaliacoes/` | n: `transformada.de.hough.md` |
| Avaliação CP1 (tampas azuis/pretas) | `avaliacoes/` | `atividade.desafio.segmentacao.pdf` · `dados.desafio.segmentacao.png` (imagem `cp1.png`) |
| Avaliação CP04 (estrela do mar + Hough) | `avaliacoes/` | `atividade.checkpoint.segmentacao.hsv.pdf` · `dados.estrela.do.mar.jpg` · `dados.espaco.cores.hsv.png` |
| Receitas prontas | `lab.receitas.prontas/` | `snippets_uteis/00_Receitas_Prontas.ipynb` (`encontrar_coordenada_por_cor`, `contar_objetos_por_area`, `extrair_bordas`; sem OCR) · i: `imagens/busca_pessoa_mar.png`, `imagens/contagem_comprimidos.png`, `imagens/exemplo_morfologia_filtros.png` |
| Índices da matéria (não são aula) | raiz | `moc.visao.computacional.md`, `depara.md`, `CLAUDE.md`, `gerar_notas.py` (gerador de notas antigas, sem relação com OCR) |

Nenhuma fatura, comprovante ou conta de serviço (Enel, Sabesp, Claro) existe no material. A única "nota" é a **nota fiscal de supermercado** da aula de OCR, que não está como arquivo (ver seção 5).

## 2. Técnicas ensinadas

**Pipeline de OCR da aula** (`perspectiva.ocr/`): aquisição → pré-processamento (perspectiva, cinza, binarização) → localização (Canny + contorno do documento, citado no slide) → reconhecimento (`pytesseract`) → decisão.

Pré-processamento: `cv2.cvtColor(..., COLOR_BGR2GRAY)`; `cv2.threshold(..., THRESH_BINARY + THRESH_OTSU)`; filtros de média, gaussiano e mediana (`medianBlur`); CLAHE; ajuste linear `alfa*x+beta`; `cv2.getPerspectiveTransform` + `cv2.warpPerspective`.

Localização e medição: `inRange` em HSV; operações morfológicas (erosão, dilatação, abertura, fechamento); `findContours(RETR_EXTERNAL, CHAIN_APPROX_SIMPLE)`; `contourArea`, `arcLength`, `boundingRect`, `minAreaRect`, `boxPoints`, `convexHull`; circularidade `4πA/P²`; Canny; Sobel/Laplaciano; Hough (`HoughLines`, `HoughLinesP`, `HoughCircles`); diferença entre quadros (`absdiff`).

Classificação: `sklearn.svm.SVC` com `joblib` (`dump`/`load`), feature única (circularidade) em `classificador.svm/`.

Faces: Haar Cascade (`.xml`), dlib HOG e landmarks 5/68 pontos, MediaPipe (malha e mão), EAR para fadiga.

**OCR (único motor ensinado): Tesseract via `pytesseract`.**
- `pytesseract.image_to_string(img, lang="por")` devolve texto.
- `pytesseract.image_to_data(img, lang="por", output_type=pytesseract.Output.DICT)` devolve por palavra: `text`, `conf` (0-100, `-1` para blocos sem texto), `left`, `top`, `width`, `height`, `block_num`, `line_num`, `par_num`.
- No Windows: `pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"` (ou `Program Files (x86)`).
- Pacote de idioma `por` obrigatório (`tesseract-ocr-por` no apt; `por.traineddata` no Windows).
- Notas do professor: texto horizontal e fundo claro; ~300 dpi (letra de 20-30 px); binarização agressiva pode apagar "°C", "1/2"; testar `image_to_string` em cinza e em binária e comparar.
- Não ensinados: EasyOCR, PaddleOCR, reconhecimento de layout, extração por campo/regex, OCR em documento sem perspectiva corrigida.

**Métricas ensinadas:** só a `conf` por palavra do Tesseract (exemplo de limiar: 70%) e confiança média. Não há acurácia, precisão, recall, CER ou F1 no material (grep em notas, código e slides extraídos não achou nenhum). Para o PDF da GS, métricas de extração contra gabarito terão de ser definidas por conta própria.

**Limitação relevante para a GS:** o código da aula usa **coordenadas fixas** para os quatro cantos (`origem = [[545,198],[1063,251],[168,870],[999,1036]]`). O enunciado do CP1 proíbe coordenadas pré-definidas, e o slide sugere detectar o documento por Canny + `findContours`. Para três empresas com layouts diferentes, a detecção automática dos cantos é necessária e não está pronta no material.

## 3. Trechos de código-padrão do professor (curtos, para seguir o estilo)

Perspectiva (`perspectiva.ocr/pratica.perspectiva.rotacao.nota.fiscal.py`):
```python
origem = np.float32([[545,198],[1063,251],[168,870],[999,1036]])  # sup-esq, sup-dir, inf-esq, inf-dir
largura, altura = 620, 965
destino = np.float32([[0,0],[largura-1,0],[0,altura-1],[largura-1,altura-1]])
M = cv2.getPerspectiveTransform(origem, destino)
corrigida = cv2.warpPerspective(imagem, M, (largura, altura))
```

Pré-processamento antes do OCR (`perspectiva.ocr/preparo.de.imagem.para.ocr.md`):
```python
cinza = cv2.cvtColor(corrigida, cv2.COLOR_BGR2GRAY)
_, binaria = cv2.threshold(cinza, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
texto = pytesseract.image_to_string(binaria, lang="por")
```

OCR com confiança por palavra (`perspectiva.ocr/pratica.ocr.tesseract.completo.py`, trecho):
```python
dados = pytesseract.image_to_data(imagem, lang="por", output_type=pytesseract.Output.DICT)
for i in range(len(dados["text"])):
    palavra = dados["text"][i].strip()
    if not palavra: continue
    confianca = float(dados["conf"][i])
    if confianca < 0: continue          # bloco sem texto
    # ... confianca < 70 -> palavra suspeita
```

Contornos e caixas (`contornos.medicoes/pratica.mascara.contornos.medicoes.completo.py`, trecho):
```python
contornos, _ = cv2.findContours(mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
for contorno in contornos:
    area = cv2.contourArea(contorno)
    x, y, w, h = cv2.boundingRect(contorno)
    retangulo = cv2.minAreaRect(contorno); pontos = cv2.boxPoints(retangulo).astype(int)
```

Otsu para máscara de peça (`classificador.svm/pratica.treinamento.classificador.svm.py`):
```python
_, mascara = cv2.threshold(cinza, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
if mascara[0, 0] == 255: mascara = cv2.bitwise_not(mascara)   # peça branca, fundo preto
```

Estilo: português nos comentários e nomes (`imagem`, `texto`, `caminho_saida`), blocos separados por comentários `# ----`, caminhos de tesseract testados numa lista com `for ... else: raise FileNotFoundError`, e `cv2.imshow` + `waitKey(0)` nos scripts.

## 4. Ambiente usado em aula

- **OCR:** Google Colab (Ubuntu). Instala com `!apt-get install -y -qq tesseract-ocr tesseract-ocr-por` e `%pip install -q opencv-python pytesseract`. Usa `from google.colab.patches import cv2_imshow` e caminhos `/content/...`. Converte BGR→RGB antes do `image_to_string` no notebook (o `.py` passa o BGR direto).
- **Demais práticas:** Jupyter local ou scripts `.py` com caminhos relativos; `pip install opencv-python matplotlib numpy` nas células.
- **Versões observadas no ambiente do aluno (Windows):** Python 3.11.9; `opencv-python 5.0.0.93` com `numpy>=2` (saída de `pip` no notebook `binarizacao.otsu.regiao.interesse/pratica.contagem.comprimidos.otsu.ipynb`). Não há `requirements.txt` nem versões fixadas no material.
- Bibliotecas que aparecem nos `.py`/`.ipynb`: cv2, numpy, pytesseract, matplotlib, sklearn, joblib, dlib, ipywidgets, pyserial (`serial`, para Arduino), csv, math, pathlib.
- Não há `.py` com `import pytesseract` fora da pasta `perspectiva.ocr/`.

## 5. Arquivos de exemplo para OCR

| Arquivo | Status | Observação |
|---|---|---|
| `notafiscal.png` | **Ausente** na origem | Entrada da correção de perspectiva. Os dois PNG embutidos nos outputs de `perspectiva.ocr/pratica.perspectiva.rotacao.ipynb` (imagem original e corrigida) podem servir de base, sem garantia de resolução original. |
| `notafiscal_alinhada.png` | **Ausente** (gerado pelo script `pratica.perspectiva.rotacao.nota.fiscal.py`) | Entrada do OCR. |
| Texto de referência da aula | no output de `pratica.ocr.tesseract.leve.ipynb` | Saída de exemplo: "SUPERMERCADO BOM PREÇO / Rua das Flores, 123 / Vila Nova - São Paulo - SP / CNPJ: 12.345.678/0001-90 / ... / TOTAL 31,80 / Cartão de Débito". Documento fictício, útil como baseline de OCR. |
| `imagens/doc-escuro.png` (`histogramas.brilho.contraste/`) | Presente | Documento escuro; teste de CLAHE/Otsu. |
| `imagens/contagem_comprimidos_problema.png` (`binarizacao.otsu.regiao.interesse/`) | Presente | Caso de limiar que falha (iluminação irregular). |
| `lab.receitas.prontas/imagens/*.png`, `imagens/*.png` | Presentes | Sem texto de fatura. |

Nenhum arquivo de fatura, conta ou comprovante real foi encontrado. Não há dado pessoal no material de OCR.

## 6. Pendências e o que quebra

- Notebooks com outputs de imagem pesam 1-5 MB; não copiar para o repo (só o briefing).
- O `CLAUDE.md` da origem diz que a matéria tem arquivos ausentes (`notafiscal.png`, `bolinha.png`, `treino/`), e que os modelos `.dat` pesados ficam fora do git.
- Pontos que a GS exige e o material não cobre: detecção automática do documento e dos cantos, identificação do tipo/empresa da fatura, separação entre endereço do titular e demais endereços, validação contra gabarito e integração com o MVP.
