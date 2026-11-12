# {{titulo}}

## 1. Resumo e links

O objeto escolhido é o **ponto de ônibus de bairro de São Paulo que só tem a placa da SPTrans presa no poste**: sem previsão de chegada, sem luz e sem ver quem se aproxima por trás. O redesign são **duas unidades fixadas no poste existente, sem obra civil**, ligadas por cabo em eletroduto metálico. A **unidade superior** (a partir de 2,74 m, fora do alcance de vandalismo) leva o painel solar inclinado a 23°, a caixa de eletrônica e bateria, o LED com sensor de presença e o espelho convexo de Ø180 mm. A **unidade de leitura** (centro da tela a ~1,50 m) leva só o display e-ink de 7,5" com a previsão do próximo ônibus (API Olho Vivo da SPTrans), em caixa reforçada, para leitura confortável por pessoas com baixa visão, idosos e cadeirantes. A solução é passiva: sem app, sem QR code, sem campanha.

O módulo é a parte física do Zonari, o app de mapa de risco por hexágono H3 para quem anda a pé em SP. Os hexágonos de maior atenção do Zonari cruzados com os pontos sem abrigo indicam onde instalar primeiro.

- Pasta com CAD, arquivos de fabricação, fotos e textos: {{repo_pasta}}
- MVP do Zonari: {{mvp_url}}
- Publicação no MakerWorld: {{makerworld_link}}
- Repositório: {{repo_url}}

## 2. Etapas do enunciado e critérios

| Etapa | O que o enunciado pede | Onde está neste PDF | Critério (pontos) |
| --- | --- | --- | --- |
| 01 Escolher e observar | Fotos no local, quem é afetado | Seção 3 | Diagnóstico (2,0) |
| 02 Medir | Trena ou paquímetro, croqui simples | Seção 3 (medidas e croqui cotado) | Diagnóstico (2,0) |
| 03 Modelar o original | CAD simplificado ao que importa | Seção 4 | Modelo do original (2,0) |
| 04 Redesenhar | Versão melhorada em CAD, lado a lado | Seção 4 | Modelo do redesign (3,0) |
| 05 Fabricar | 1 peça a laser e 1 em 3D, arquivos e fotos | Seções 5 e 6 | Peças fabricadas (3,0) |
| 06 Comparar e publicar | Antes e depois, ODS, MakerWorld | Seções 7 a 10 | Antes e depois e ODS (2,0); MakerWorld (1,5); PDF (0,5) |

Peça baixada integrada (bônus de até +0,5): ver seção 10.

## 3. Diagnóstico do original

![Foto de campo 1: o ponto de ônibus de longe (de dia)](../campo/ponto_longe.jpg)

![Foto de campo 2: a placa de perto, com régua ou trena à vista](../campo/placa_perto.jpg)

![Foto de campo 3: a fixação da placa no poste](../campo/fixacao_poste.jpg)

![Croqui cotado do original (gerado do CAD)](../renders/cotas_original.png)

@incluir textos/diagnostico.md

## 4. CAD: original e redesign lado a lado

![Original e redesign lado a lado](../renders/lado_a_lado.png)

![Modelo do original em CAD](../renders/original.png)

![Modelo do redesign em CAD](../renders/redesign.png)

![Croqui cotado do redesign](../renders/cotas_redesign.png)

![Vista explodida do redesign](../renders/explodida.png)

@incluir textos/redesign.md

## 5. Fabricação: arquivos e peças

**Kit mínimo fabricado:** `painel_frontal_tela` (corte e gravação a laser) e `moldura_display` (impressão 3D). Juntas formam o protótipo da unidade de leitura e cumprem a exigência de 1 peça a laser e 1 impressa em 3D. O CAD completo (9 STL e 4 peças de laser, ~128 h de impressão no total, estimativa) está nos arquivos abaixo como material disponível e opcional.

![Render do kit mínimo (painel frontal a laser + moldura impressa)](../renders/kit_minimo.png)

Todos os arquivos no repositório:

@arquivos

@prancha laser

@prancha 3d

Especificação de fabricação (gerada pelo CAD):

@codigo fabricacao/LEIA-ME.txt

## 6. Protótipo fabricado: fotos

![Foto do protótipo 1: painel frontal cortado e gravado a laser (tela simulada)](../campo/prototipo/laser.jpg)

![Foto do protótipo 2: moldura do display impressa em 3D](../campo/prototipo/impressao_3d.jpg)

![Foto do protótipo 3: unidade de leitura montada (painel frontal + moldura)](../campo/prototipo/montado.jpg)

![Foto do protótipo 4 (opcional): unidade de leitura no poste ou em bancada, ao lado do original](../campo/prototipo/no_poste.jpg)

## 7. Antes e depois e ODS

@incluir textos/antes_depois.md

## 8. Energia

@incluir textos/energia.md

## 9. CAPEX e OPEX

@incluir textos/capex.md

## 10. Publicação no MakerWorld

Link da publicação: {{makerworld_link}}

A publicação reúne título, descrição em português e inglês, fotos reais do protótipo, o kit mínimo em destaque (`painel_frontal_tela` e `moldura_display`) mais o CAD completo como arquivos opcionais (STL e DXF/SVG) e o crédito da peça baixada. O rascunho completo (descrição, tags, instruções de impressão e de corte, crédito e passo a passo) está em {{repo_pasta}}/textos/makerworld.md.

**Peça baixada (bônus):** os candidatos pesquisados estão em {{repo_pasta}}/pesquisa/makerworld_bonus.md, com autor e licença ainda por verificar (o MakerWorld bloqueou a leitura automática). O crédito definitivo (nome da peça, autor, link, licença e a função no módulo) é preenchido na publicação.

## 11. Links

- Pasta do projeto no repositório: {{repo_pasta}}
- Arquivos de impressão 3D: {{repo_pasta}}/fabricacao/impressao_3d
- Arquivos de corte a laser: {{repo_pasta}}/fabricacao/laser
- CAD paramétrico (Python): {{repo_pasta}}/cad
- MVP do Zonari: {{mvp_url}}
- MakerWorld: {{makerworld_link}}
- API Olho Vivo (SPTrans): https://www.sptrans.com.br/desenvolvedores/
