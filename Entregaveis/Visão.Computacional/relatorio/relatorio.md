# Zonari - OCR de comprovante de residência

- Aluno: Gustavo Bezerra Assumção - RM 553076
- Disciplina: Applied Computer Vision (Visão Computacional) - Professor: Wilians Douglas Conde Souza - Turma: 4ESPR
- Projeto: Zonari (Global Solution FIAP 2026 - CitizenTech)
- Repositório público: link abaixo

[https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Vis%C3%A3o.Computacional](https://github.com/Gustavo-b017/GS.26.Zonari/tree/main/Entregaveis/Vis%C3%A3o.Computacional)

Código, dataset e testes ficam na pasta `Entregaveis/Visão.Computacional/` do repositório (ver `README.md` para reproduzir; `demo.ipynb` roda o pipeline passo a passo, inclusive no Colab).

## 1. Problema e papel no Zonari

O Zonari é um app de segurança comunitária por bairro: a cidade é dividida em hexágonos H3 e o produto cruza os boletins de ocorrência da SSP-SP com relatos de moradores. Um relato de quem **mora** no hexágono vale mais que o de um visitante, então o cadastro precisa descobrir **em qual hexágono o morador vive**, sem pedir que ele digite tudo e sem aceitar qualquer endereço como verdade.

A solução de Visão: o morador fotografa uma conta de consumo (energia, água ou telecom). O componente lê a foto, corrige a perspectiva, identifica a empresa, extrai o **endereço do titular** (e não o da sede, da agência ou da central, que também aparecem na fatura), mostra o resultado para o morador **confirmar ou corrigir**, e entrega ao MVP um `h3_index` (res. 9, aresta de cerca de 170 m). Empresas tratadas: **Enel** (energia), **Sabesp** (água e esgoto) e **Claro** (telecom), escolhidas pelo autor.

## 2. Arquitetura do pipeline

```
 foto do celular
    |
    v
 [1] Perspectiva: 3 métodos (cor de fundo Lab / Canny / Otsu) -> findContours -> approxPolyDP
     -> 4 cantos -> getPerspectiveTransform + warpPerspective  => página A4 retificada (1240x1754)
    |
    v
 [2] Pré-processamento: cinza -> deskew -> normalização de iluminação -> mediana 3x3
    |
    v
 [3] OCR: Tesseract (lang por) via image_to_data (palavra, confiança, caixa) -> linhas/colunas
    |        (faixa do cabeçalho lida à parte: texto claro sobre fundo colorido)
    v
 [4] Empresa: palavras-chave ponderadas, tolerantes a 1 letra de erro de OCR
    |
    v
 [5] Endereço do titular: candidatos (rua + número, linhas seguintes) -> score por âncoras
     positivas (por empresa) x negativas (sede, agência, central, posto, CNPJ) -> campos estruturados
    |
    v
 [6] Validação (CEP, UF, número) -> sugestão + confiança  -->  usuário CONFIRMA/CORRIGE
    |
    v
 [7] Geocodificação (tabela local / Nominatim opcional) -> lat/lng -> H3 res. 9  => MVP
```

Cada etapa é um módulo de `pipeline/` (um arquivo, uma responsabilidade); `pipeline/executar.py` só orquestra. A API (`api/main.py`) expõe as etapas 1 a 6 em `POST /comprovantes/ocr` e a etapa 7 em `POST /comprovantes/confirmar`.

## 3. Técnicas por etapa e por quê

- **Perspectiva sem coordenadas fixas.** A aula mostra `getPerspectiveTransform` com 4 pontos digitados à mão; aqui os cantos são detectados. Nenhum método único bastou no dataset: o Canny cortou o canto da fatura da Sabesp por causa do bloco azul do cabeçalho, e a segmentação por cor de fundo falha quando a sombra deixa parte do papel parecida com a mesa. Por isso rodam três segmentações (distância em Lab até a cor da mesa, Canny com fechamento, Otsu), cada uma reduzida a 4 vértices por `approxPolyDP` (epsilon crescente) e filtrada por área (20% a 98% do quadro) e proporção A4 (tolerância de 20%); vence o maior quadrilátero válido. O destino é fixo em A4 porque comprovantes são A4, o que também normaliza a escala para o OCR.
- **Pré-processamento.** Divisão da imagem por uma estimativa do fundo (fechamento morfológico + mediana grande) remove sombra e gradiente de luz; mediana 3x3 tira ruído; `deskew` corrige inclinação residual por `minAreaRect` dos pixels de tinta. Testei CLAHE e binarizações (Otsu e adaptativa) em uma ablação (seção 5): **pioraram** o OCR, porque amplificam o ruído do papel e quebram traços finos, então o padrão é o mais simples que ganhou.
- **OCR.** `pytesseract.image_to_data` com `lang="por"` e modo de segmentação psm 4: devolve palavra, confiança e caixa. Palavras são agrupadas em linhas e as colunas lado a lado são separadas por vão horizontal. Palavras com confiança abaixo de 35 não entram nas linhas de extração. Se o melhor candidato sai inválido, relê com o modo de segmentação psm 6 e fica com o de menos erros de validação.
- **Cabeçalho invertido.** Logo e título costumam ser texto claro sobre faixa colorida, que o Tesseract ignora no OCR da página inteira (a fatura da Enel perdia o nome da empresa). A faixa superior (20%) é binarizada por Otsu, invertida se escura, e lida à parte só para classificar.
- **Identificação da empresa.** Palavras-chave com peso (marca 5, termos do domínio 1 a 2) em texto sem acento; marcas aceitam 1 letra de erro (`SequenceMatcher` >= 0,8). Abaixo de 3 pontos, a resposta é `desconhecida` (nunca chuta).
- **Endereço do titular x demais endereços.** A fatura sempre traz outros endereços (sede, posto/agência, central). Cada candidato recebe score: +3 se um rótulo do titular aparece logo acima (`ENDEREÇO DA INSTALAÇÃO` na Enel, `LOCAL DE CONSUMO` na Sabesp, `ENDEREÇO DE COBRANÇA` na Claro), -4 se há rótulo de outro endereço (`SEDE`, `AGÊNCIA`, `ATENDIMENTO`, `POSTO`, `CENTRAL`, `CORRESPONDÊNCIA`, `CNPJ`, `FILIAL`, `MATRIZ`), +1 com CEP, +0,5 com UF. A **confiança** é uma logística da margem entre o 1º e o 2º candidato multiplicada pela confiança média do OCR das linhas do 1º.
- **Validação.** CEP no formato 00000-000, UF válida, número em dígitos ou S/N, campos obrigatórios; erros em PT-BR prontos para a tela.

### Pipeline etapa a etapa (um exemplo por empresa)

Padrão do checkpoint 1 (CP1) da aula: cada etapa na ordem, com máscara, região, critério e saída. As figuras vêm de `python -m avaliacao.etapas`, que chama as mesmas funções do pipeline (nada é reimplementado para a figura).

- **1 e 2. Foto e máscaras.** As três segmentações da perspectiva lado a lado (cor de fundo em Lab, Canny com fechamento, Otsu com morfologia). Cada uma é válida ou não; nenhuma é "a certa" sempre (a Canny quebra no cabeçalho azul da Sabesp, por exemplo).
- **3. Quadrilátero.** `findContours` nos 5 maiores contornos de cada máscara, `approxPolyDP` até sobrar 4 vértices. **Descarta** o que ocupa menos de 20% ou mais de 98% do quadro ou não tem proporção A4 (tolerância 20%); vence o maior válido (título do painel mostra o método vencedor).
- **4. Página corrigida.** `warpPerspective` para A4 1240x1754, que também padroniza a escala para o OCR.
- **5. Pré-processada.** Cinza, deskew, divisão pelo fundo estimado (tira sombra) e mediana 3x3.
- **6. Caixas do OCR.** Saída do `image_to_data`; **descarta** palavras com confiança < 35 (caixas vermelhas), que não entram nas linhas de extração.
- **7 e 8. Saída.** Candidatos de endereço com score e motivo: o de maior score é **aceito** (verde na página) e os demais **descartados** (âncora negativa: agência, sede...).

![Enel (enel_02_forte): etapas do pipeline](../resultados/etapas_enel.png)

![Sabesp (sabesp_02_forte): etapas do pipeline](../resultados/etapas_sabesp.png)

![Claro (claro_02_forte): etapas do pipeline](../resultados/etapas_claro.png)

### Técnicas além da aula e o que veio direto dela

Usado **diretamente da aula**: Canny, `findContours`, `getPerspectiveTransform`/`warpPerspective`, Otsu (testado como alternativa e como máscara), operações morfológicas (abertura e fechamento), filtro de mediana, `pytesseract` com idioma `por` e `image_to_data` com confiança por palavra.

**Além da aula**, e por quê:

- **Distância em Lab em vez de HSV para a máscara de fundo.** O HSV da aula separa bem por matiz, mas papel branco e mesa cinza ou marrom escura têm matiz instável (saturação baixa); a distância euclidiana em Lab é perceptualmente uniforme e compara a luminosidade e a cor juntas contra a mediana da moldura da foto.
- **`approxPolyDP`.** O contorno do papel tem centenas de pontos (borda ruidosa, cantos arredondados pelo blur); reduzi-lo a 4 vértices dá os pontos que o `getPerspectiveTransform` exige sem digitar coordenadas.
- **`SequenceMatcher` (biblioteca padrão).** Tolerar 1 letra de erro do OCR na marca e comparar logradouros com a tabela; é aproximação de texto, não visão, e evita dependência extra.
- **Score logístico e regex.** O texto da fatura é estruturado por rótulos, então regex de logradouro + score de âncoras separam o titular dos demais endereços de forma explicável (cada candidato guarda o motivo); a logística transforma a margem entre o 1º e o 2º candidato em confiança 0-1 para decidir a revisão reforçada.
- **H3.** Índice hexagonal que o produto já usa para agregar ocorrências; guardar o hexágono (res. 9) e o ponto do logradouro, em vez do endereço digitado, reduz o dado guardado (minimização da LGPD).

## 4. Dataset sintético e gabarito

Sem dado pessoal real: `sintetico/` gera faturas **fictícias** com PIL. Nomes são combinações de listas fixas, CPFs têm formato correto mas dígito verificador **inválido**, e números de conta e códigos de barras são aleatórios. Cada empresa tem layout próprio (faixa, tabelas e posição dos blocos diferentes), sem logotipo real (só o nome em texto) e com marca d'água "documento sintético fictício". Cada fatura traz **3 endereços**: o do titular e dois distratores (posto/agência/central e a sede real da empresa, endereço público corporativo).

O endereço do titular é sorteado de uma **tabela curada de 42 logradouros reais de São Paulo** (endereço público de rua, sem pessoa real) com CEP e lat/lng aproximados em nível de logradouro. A "foto de celular" é simulada: perspectiva e rotação aleatórias, fundo de mesa com textura, sombra projetada, iluminação desigual (gradiente e mancha), blur gaussiano, ruído e compressão JPEG, em 3 níveis (**leve, média, forte**). São **45 imagens** (15 por empresa, seed 42, reprodutível) e o `gabarito.json` guarda empresa, nível, endereço estruturado, lat/lng, `h3` esperado e os 4 cantos reais do papel (para medir a perspectiva).

## 5. Métricas obtidas

Todos os números vêm de `python -m avaliacao.rodar` sobre as 45 imagens (arquivos em `resultados/`). Comparação campo a campo **normalizada** (sem acento, caixa e espaços extras); CER = distância de edição / tamanho do gabarito. Perspectiva correta = maior erro de canto <= 2% da diagonal da foto. H3 correto = hexágono geocodificado a partir do endereço **extraído** (sem correção humana) igual ao do gabarito.

| Grupo | N | Identif. empresa | Perspectiva (erro de canto <= 2%) | Logradouro | Número | CEP | Endereço completo | CER médio | H3 | Tempo (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| **Geral** | 45 | 100% | 98% | 98% | 98% | 98% | 93% | 0.021 | 98% | 1.0 |

| Empresa | N | Identif. empresa | Perspectiva | Logradouro | Número | CEP | Endereço completo | CER médio | H3 | Tempo (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| claro | 15 | 100% | 100% | 93% | 93% | 93% | 87% | 0.055 | 93% | 0.9 |
| enel | 15 | 100% | 93% | 100% | 100% | 100% | 93% | 0.007 | 100% | 1.1 |
| sabesp | 15 | 100% | 100% | 100% | 100% | 100% | 100% | 0.000 | 100% | 1.0 |

| Distorção | N | Identif. empresa | Perspectiva | Logradouro | Número | CEP | Endereço completo | CER médio | H3 | Tempo (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| forte | 15 | 100% | 93% | 100% | 100% | 100% | 87% | 0.028 | 100% | 1.0 |
| leve | 15 | 100% | 100% | 100% | 100% | 100% | 100% | 0.000 | 100% | 1.0 |
| media | 15 | 100% | 100% | 93% | 93% | 93% | 93% | 0.034 | 93% | 1.0 |


Resumo geral: empresa identificada em **100%**; perspectiva correta em **98%** (IoU médio dos quadriláteros 0.989); logradouro 98%, número 98%, CEP 98%, bairro 93%, cidade 100%, UF 100%, complemento 100%; logradouro+número+CEP juntos 98%; endereço completo 93%; **H3 correto em 98%**; CER médio do endereço 0.021 (logradouro 0.013); tempo médio 1.0 s por imagem (CPU, sem GPU). Por empresa, H3 correto: Enel 100%, Sabesp 100%, Claro 93%. Por distorção: leve 100%, média 93%, forte 100% (endereço completo: 100%, 93%, 87%).

### Ablação do pré-processamento e da perspectiva

| Configuração | Identif. empresa | Logradouro | CEP | Endereço completo | H3 | Tempo (s) |
|---|---|---|---|---|---|---|
| pré-proc: cinza | 100% | 96% | 96% | 91% | 96% | 0.9 |
| pré-proc: iluminação | 100% | 96% | 96% | 89% | 96% | 1.0 |
| pré-proc: iluminação+mediana **(padrão)** | 100% | 98% | 98% | 93% | 98% | 1.0 |
| pré-proc: iluminação+CLAHE+mediana | 100% | 84% | 84% | 82% | 84% | 1.0 |
| pré-proc: binária adaptativa | 100% | 89% | 84% | 60% | 69% | 1.1 |
| pré-proc: binária Otsu | 100% | 78% | 87% | 58% | 82% | 0.9 |
| sem correção de perspectiva (pré-proc padrão) | 89% | 58% | 56% | 47% | 53% | 1.2 |


Leituras: (1) **sem correção de perspectiva** o endereço completo cai de 93% para 47%, o H3 de 98% para 53% e a identificação da empresa para 89%, então a etapa 1 é o maior ganho individual; (2) CLAHE e binarização pioram, mediana ajuda um pouco (a diferença entre as três melhores variantes é de até 2 imagens em 45, então é indício, não prova estatística).

### Exemplos antes e depois

Painéis (foto original à esquerda; página corrigida à direita, endereço do titular em verde):

![Enel, distorção forte](../resultados/exemplos/enel_02_forte.png)

![Sabesp, distorção forte](../resultados/exemplos/sabesp_02_forte.png)

![Claro, distorção forte](../resultados/exemplos/claro_02_forte.png)

### Falhas observadas (3 imagens com algum campo errado)

- `enel_02_forte`: campos errados = bairro
- `claro_01_media`: campos errados = logradouro, numero, bairro, cep
- `claro_08_forte`: campos errados = bairro

Confiança do endereço nas falhas: enel_02_forte: 0.92, claro_01_media: 0.48, claro_08_forte: 0.91. Nas imagens corretas a média é 0.91 e o mínimo 0.88. Os erros de **bairro** vêm de uma linha curta perdida pelo OCR ou de ruído colado da coluna vizinha (o hexágono continua certo, porque a localização usa logradouro e CEP). O erro perigoso é trocar o titular por um distrator quando a linha do titular é lida errado: acontece uma vez, e é justamente o caso de **confiança baixa**, por isso a API devolve `revisao_reforcada = true` quando a confiança fica abaixo de 0,70 **ou** quando algum campo obrigatório do endereço (inclusive o bairro) vem vazio, com um `aviso` dizendo qual, e a tela pede conferência atenta. A perspectiva falha em 1 imagem (`enel_11_forte`): sombra forte deixa um canto do papel parecido com a mesa e o quadrilátero fica deslocado mais de 2%.

Testes automatizados: **21 testes** (`python -m pytest -q`, cerca de 10 s), por arquivo:

- `tests/test_extracao.py` (5): extração e validação do endereço com texto fixo, classificação da empresa, titular x sede/agência e geocodificação com tolerância a ruído de OCR.
- `tests/test_perspectiva.py` (2): cantos detectados sem coordenadas fixas e fallback para a imagem original quando não há documento.
- `tests/test_pipeline.py` (3): ponta a ponta em 3 imagens geradas na hora, uma por empresa.
- `tests/test_api.py` (8): upload, rejeição de arquivo inválido e de imagem grande demais em pixels (413), confirmação, 422 para endereço inválido ou não localizado, CEP que não basta sozinho e revisão reforçada.
- `tests/test_etapas_robustez.py` (2): a figura etapa a etapa e a restauração do gerador padrão após a robustez.
- `tests/test_cli.py` (1): a CLI imprime JSON válido com a empresa certa.

## 6. Integração com o MVP

**Estado atual.** O MVP Zonari está no ar em https://zonari-gs-f4baa2dudmcwenh9.eastus-01.azurewebsites.net (Azure App Service; `GET /api/health` respondeu 200 em 13/11/2026). É um único container (`app/Dockerfile`) com a API FastAPI e o front React; o banco é Postgres no Supabase. A Visão roda dentro desse container: a imagem copia `pipeline/`, `geo/` e `tessdata/` para `/app/visao`, e o backend os importa pelo adaptador `app/backend/zonari_api/moradia/infra.py`. A demonstração standalone da Visão (`api/`, `/`) continua disponível e usa o mesmo pipeline. OCR real validado em 13/11/2026 dentro de um container construído localmente a partir do mesmo `app/Dockerfile`: 18 testes de moradia passaram e 3 amostras foram lidas via `POST /api/casa/ocr` (`evidencias/ocr_container.md`). A chamada de OCR na instância do Azure não foi exercitada.

**Como o OCR entra no fluxo do morador.**

1. Na tela de cadastro da casa, o morador escolhe fotografar a conta de consumo ou marcar a casa no mapa.
2. Pela foto, o front envia a imagem a `POST /api/casa/ocr` (autenticado). O adaptador chama `pipeline.executar.processar` e devolve empresa, tipo, endereço do titular, confiança, `revisao_reforcada`, `aviso` e a imagem corrigida. **Nada é gravado nesta etapa.**
3. O morador vê os campos pré-preenchidos e editáveis, ao lado da imagem corrigida, e confirma ou corrige.
4. `POST /api/casa/confirmar` recebe o endereço e a `origem` (`ocr_confirmado`, `ocr_corrigido` ou `digitado`). O backend valida de novo com `pipeline.validar` (a tela só exibe o erro), geocodifica com `geo.geocodificar` e grava o hexágono H3 res. 9. Erros 422 trazem `codigo` (`endereco_invalido` ou `endereco_nao_localizado`) e `erros[]`.
5. Se o endereço não é localizado (fora da tabela de 42 logradouros), o morador marca a casa no mapa: `POST /api/casa/manual` (lat/lng dentro de SP) grava com `origem = manual`, sem passar pela Visão.

**O que é gravado.** Tabela `casas`: `usuario_id`, `lat`, `lng`, `h3` e `origem`. O código grava, além do h3, a lat e a lng do ponto geocodificado (nível de logradouro) e a origem. Não grava a foto nem o endereço digitado.

**Uso no MVP.** A casa aparece no Círculo: `GET /api/circulo` devolve o nível do hexágono do morador (`nivel_casa`), e o front mostra esse nível como selo do membro. Além disso, a origem entra no score dos relatos (abaixo).

**Peso de morador verificado no score.** Um ponto de atenção (relato) confirmado e ativo soma 0,08 ao score do hexágono; se o autor ou algum confirmador do ponto é morador verificado do território, soma 0,12 (`PESO_MORADOR = 1,5`, valor inicial ajustável). Morador verificado é quem tem casa com `origem` `ocr_confirmado` ou `ocr_corrigido`, ou seja, comprovante lido pelo OCR, e cujo `casa.h3` está no hexágono do ponto ou em um vizinho (`grid_disk` com `RAIO_MORADOR_K = 1`). Casas com `origem` `digitado` ou `manual` não contam. Um ponto conta uma vez, mesmo que autor e confirmador sejam ambos verificados, e o score continua limitado a 1.

**Onde está e como é testada.** A regra mora em `territorio/dominio.py` (`score`, `morador_verificado`, `PESO_MORADOR`, `RAIO_MORADOR_K`); a contagem de confirmados com morador vem de `atencao/aplicacao.confirmados_com_morador_por_h3`. O mapa (`GET /api/hexagonos`) e o detalhe do hexágono usam a mesma regra. Está coberta por `app/backend/tests/territorio/test_morador_verificado.py` (18 casos, entre eles elegibilidade por origem e por raio, ponto contado uma vez, usuário sem casa e autor anonimizado).

**Efeito para o usuário.** O comprovante verificado dá mais peso aos relatos de quem mora no território, e o nível do hexágono sobe mais rápido quando moradores confirmam.

A demonstração da Visão (`/`) tem rótulos associados, foco visível, navegação por teclado, mensagens em região `aria-live` e contraste AA.

## 7. IA responsável, humano no circuito e LGPD

- **Humano no circuito.** O OCR só **sugere**. Nenhum hexágono é produzido sem `POST /comprovantes/confirmar`, ou seja, sem o morador ter conferido ou corrigido o endereço. A confiança é exposta e a revisão é reforçada quando baixa; o sistema não decide pelo cidadão.
- **Minimização e LGPD.** A foto é decodificada em memória e não é gravada nem logada (o Starlette pode guardar em arquivo temporário uploads acima de 1 MB, apagado ao fim da requisição). O MVP grava o hexágono (`h3`, área de cerca de 0,1 km2), `lat`, `lng` e `origem` (ver §6). O CPF e o nome que aparecem na foto não viram campos extraídos nem são retornados pelo MVP; o texto bruto do OCR só sai na demonstração standalone, com `?texto_bruto=true`, e nunca no MVP. O dataset de teste é sintético e todo dado é fictício.
- **Sem envio a terceiros por padrão.** Tesseract roda local e a geocodificação usa tabela local. O fallback Nominatim fica desligado (`ZONARI_NOMINATIM=1` liga) e envia só logradouro, número, cidade e UF, com User-Agent genérico.
- **Limites e vieses.** O sistema falha mais com foto borrada ou cortada e com layout desconhecido; nesses casos devolve `desconhecida` ou confiança baixa e o morador pode digitar (`origem = manual`). Isso resolve a falha do OCR, mas **não** a da geocodificação: a tabela local cobre só 42 logradouros, e qualquer endereço fora dela (ou com CEP, cidade ou UF que não combinam) é recusado com 422 `endereco_nao_localizado`, mesmo digitado à mão. Em produção, o morador nessa situação marca a casa no mapa (`origem = manual`), sem passar pela Visão.

## 8. Limitações e próximos passos

- **Dataset sintético.** Cada empresa tem 1 layout gerado pelo autor; faturas reais variam por região, ano e canal (PDF impresso, tela, segunda via). As métricas medem a engenharia do pipeline sobre layouts conhecidos, **não** a taxa de acerto esperada em produção. Os 100% de identificação da empresa são sobre um conjunto controlado.
- **Geocodificação.** A tabela local tem 42 logradouros (centro da rua, não do número). O CEP só localiza se o logradouro também for semelhante ao da tabela (similaridade >= 0,75) e cidade/UF forem São Paulo/SP; fora disso o endereço é recusado (`endereco_nao_localizado`). Próximo passo: ativar o geocodificador (fallback Nominatim, desligado por padrão, ou serviço pago com base de CEP) para cobrir endereços fora da tabela; até lá, o pin manual cobre esse caso. O H3 acerta em nível de logradouro; um endereço na fronteira de dois hexágonos pode cair no vizinho, e isso exige a mesma ressalva no MVP.
- **Foto cortada ou sem contorno.** Se nenhum quadrilátero A4 válido é achado (documento fora do quadro, fundo da cor do papel), o pipeline usa a imagem original sem correção, com perda de acerto como mostra a ablação. Falta orientar o usuário na captura (guia de enquadramento no app).
- **Dependência de âncoras.** Cada empresa nova ou mudança de rótulo exige ajustar `ANCORAS`/`NEGATIVAS` (dados, não código novo); aprender os rótulos a partir de exemplos reais é o próximo passo.
- **OCR clássico.** Tesseract é suficiente para texto impresso nítido, mas sofre com blur forte e baixa resolução. Próximos passos: teste com faturas reais anonimizadas e consentidas, comparação com um OCR neural e escolha do melhor por confiança.
- **Robustez fora da distribuição.** `python -m avaliacao.robustez` regera faturas com seed fixa e variações que o pipeline não viu (mesmo gerador parametrizado, sem alterar o dataset principal): âncoras renomeadas, outras fontes, resolução menor e geometria mais extrema. N pequeno (3 por empresa por variante, 9 por linha), então são indícios.

| Variante | N | Empresa | Logradouro+número+CEP | H3 |
|---|---|---|---|---|
| controle (seed novo) | 9 | 100% | 100% | 100% |
| âncoras positivas renomeadas | 9 | 100% | 89% | 89% |
| âncoras negativas renomeadas | 9 | 100% | 100% | 100% |
| fonte Calibri | 9 | 100% | 89% | 89% |
| fonte Courier New (monoespaçada) | 9 | 78% | 33% | 22% |
| resolução 55% | 9 | 100% | 100% | 100% |
| resolução 40% | 9 | 100% | 78% | 78% |
| ângulo 15° + jitter 10% + ruído | 9 | 100% | 78% | 78% |
| ângulo 25° + jitter 12% | 9 | 78% | 0% | 0% |


Nenhuma variante foi pulada.

Leitura honesta: (1) o controle (seed nova, mesma distribuição) confirma que o resultado principal não era sorte da seed 42; (2) renomear rótulos mexe pouco, mas as âncoras positivas, quando mudam, já custam um acerto, e renomear as negativas não custou nenhum neste conjunto (os outros endereços também têm CNPJ e vêm em blocos separados); (3) **tipografia monoespaçada (Courier New) degrada fortemente** a leitura, o que mostra que o pipeline está ajustado a fontes sem serifa proporcionais; (4) **resolução** de 55% ainda funciona e 40% já perde acertos (o texto fica pequeno demais para o Tesseract); (5) **geometria extrema** (ângulo de 25° com jitter de 12%) quebra o pipeline: a correção de perspectiva e o OCR deixam de acertar e o endereço do titular nunca é lido por completo neste conjunto. Esses números valem **só para 1 layout por empresa, gerado pelo autor**, com N = 9 por linha: servem para mostrar **onde** o sistema quebra, não para prometer uma taxa em fotos reais.

- **Escala.** O tempo é de cerca de 1.0 s por foto numa CPU comum; para volume, rodar atrás de fila e fixar versões de Tesseract e dados de idioma.

## 9. ODS conectados

- **ODS 11 - Cidades e comunidades sustentáveis (principal), metas 11.3 e 11.7.** Implementado (ver §6): o comprovante verificado dá peso maior (0,12 em vez de 0,08 por ponto confirmado) aos relatos de quem vive no território, o que melhora a qualidade das informações de segurança por bairro; o MVP também apoia a participação comunitária no planejamento urbano e em espaços públicos mais seguros.
- **ODS 9 - Indústria, inovação e infraestrutura.** Pipeline de visão computacional aberto e reproduzível, que automatiza uma etapa de cadastro que hoje é manual.
- **ODS 10 - Redução das desigualdades.** Reduz a barreira de digitação e permite o cadastro por foto de celular, com revisão sempre possível e alternativa manual, sem excluir quem não tem conta em nome próprio ou não consegue ser lido pelo sistema.
