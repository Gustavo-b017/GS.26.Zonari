# {{titulo}}

## 1. Resumo e mapa da rubrica

**Cidadão afetado e problema.** Quem espera ônibus em ponto de bairro de São Paulo que só tem a placa da SPTrans presa no poste: sem previsão de chegada, sem luz e sem ver quem se aproxima por trás. Idosos, pessoas com baixa visão, cadeirantes e mulheres que esperam à noite são os mais afetados (seção 2).

**Solução.** Duas unidades fixadas ao poste existente, sem obra civil, ligadas por cabo em eletroduto metálico. A **unidade superior** (a partir de 2,74 m, fora do alcance de vandalismo) leva painel solar a 23°, caixa de eletrônica e bateria, LED com sensor de presença e espelho convexo de Ø180 mm. A **unidade de leitura** (centro da tela a ~1,50 m) leva só o e-ink de 7,5" com a previsão do próximo ônibus (API Olho Vivo, SPTrans). A solução é passiva: sem app, sem QR code.

**Evidência.** CAD do original e do redesign (seções 3 e 4), kit mínimo de fabricação com 1 peça a laser e 1 impressa em 3D (seções 5 e 6), antes e depois com ODS (seção 7) e publicação no MakerWorld (seção 8). O módulo é a parte física do Zonari, app de mapa de risco por hexágono H3 para quem anda a pé em SP.

**Mapa da rubrica para as seções deste PDF**

| Etapa | Critério da rubrica (pontos) | O que o enunciado pede | Seção | Pág. |
| --- | --- | --- | --- | --- |
| 01 e 02 Escolher, observar e medir | Diagnóstico do original (2,0) | Fotos no local, medidas em croqui, quem é afetado | 2. Diagnóstico do original | {{pg2}} |
| 03 Modelar o original | Modelo do original (2,0) | CAD simplificado ao que importa | 3. Modelo do original em CAD | {{pg3}} |
| 04 Redesenhar | Modelo do redesign (3,0) | Versão melhorada em CAD, lado a lado com o original | 4. Modelo do redesign em CAD, lado a lado | {{pg4}} |
| 05 Fabricar | Peças fabricadas (3,0) | 1 peça a laser e 1 em 3D, arquivos e fotos | 5. Peças fabricadas: arquivos; 6. Peças fabricadas: fotos | {{pg5}} e {{pg6}} |
| 06 Comparar e publicar | Antes e depois e ODS (2,0) | O que falhava, o que mudou, ganho, ODS | 7. Antes e depois e ODS | {{pg7}} |
| 06 Comparar e publicar | Publicação no MakerWorld (1,5) | Título, descrição, fotos, arquivos, crédito da peça baixada, link no PDF | 8. Publicação no MakerWorld | {{pg8}} |
| Entrega | Organização do PDF (0,5) | Seções do enunciado e links clicáveis | Este mapa, sumário e seção 11 | {{pg11}} |
| Bônus | Peça baixada integrada (+0,5) | Função real no projeto, creditada com link | 8. Publicação no MakerWorld (crédito) | {{pg8}} |

Apoio ao redesign: Apêndice A (energia, seção 9), Apêndice B (CAPEX e OPEX, seção 10) e Apêndice C (especificação de fabricação).

**Links**

- Pasta com CAD, arquivos de fabricação, fotos e textos: {{repo_pasta}}
- Kit mínimo de fabricação: [fabricacao/kit_minimo]({{repo_pasta}}/fabricacao/kit_minimo)
- MakerWorld: {{makerworld_link}}
- MVP do Zonari: {{mvp_url}}
- Repositório: {{repo_url}}

## 2. Etapas 01 e 02: Diagnóstico do original

Fotos no local, medidas em croqui e quem é afetado (rubrica Diagnóstico).

![Foto de campo 1: o ponto de ônibus de longe (de dia)](../campo/ponto_longe.jpg)

![Foto de campo 2: a placa de perto, com régua ou trena à vista](../campo/placa_perto.jpg)

![Foto de campo 3: a fixação da placa no poste](../campo/fixacao_poste.jpg)

![Croqui cotado do original (gerado do CAD; medidas em mm, valores PADRAO até a medição de campo)](../renders/cotas_original.png)

@incluir textos/diagnostico.md

## 3. Etapa 03: Modelo do original em CAD

O original foi simplificado ao que importa para o problema: um poste cilíndrico (D170 mm, estimativa; faixa suportada D150 a D190) e a chapa da placa (300 x 400 x 2 mm, estimativa) presa a ele na altura de 2.300 a 2.700 mm. O modelo é paramétrico (`cad/parametros.py`): ao medir o ponto, troca-se o valor e o CAD, os renders e os arquivos de fabricação se regeneram. As medidas ainda são as do padrão, até a visita de campo (seção 2).

![Modelo do original em CAD](../renders/original.png)

## 4. Etapa 04: Modelo do redesign em CAD, lado a lado com o original

A imagem abaixo põe o original (esquerda) e o redesign (direita) na mesma escala.

![Original (esquerda) e redesign (direita) lado a lado](../renders/lado_a_lado.png)

![Modelo do redesign em CAD](../renders/redesign.png)

![Croqui cotado do redesign (alturas em mm)](../renders/cotas_redesign.png)

![Vista explodida do redesign](../renders/explodida.png)

@incluir textos/redesign.md

## 5. Etapa 05: Peças fabricadas, arquivos de fabricação

[DECIDIDO 2026-11-11] **Kit mínimo:** `painel_frontal_tela` (corte e gravação a laser) e `moldura_display` (impressão 3D). Montadas, formam o protótipo da unidade de leitura e cumprem a exigência de 1 peça a laser e 1 em 3D. O CAD completo (10 STL e 5 peças de laser, já contando as do kit e o teste de encaixe; ~128 h de impressão no total, estimativa) fica como material opcional. Pasta do kit no GitHub: [fabricacao/kit_minimo]({{repo_pasta}}/fabricacao/kit_minimo).

![Render do kit mínimo (painel frontal a laser + moldura impressa)](../renders/kit_minimo.png)

### 5.1 Procedimento de fabricação

1. **Teste de encaixe primeiro.** Imprimir e cortar a peça de teste (`kit_minimo/teste_encaixe.stl` e `teste_encaixe.dxf/.svg`) antes das peças reais. Ela serve para validar o encaixe do painel na moldura sem gastar a peça real (detalhes em `kit_minimo/LEIA-ME.txt`).
2. **Medir e ajustar.** Com paquímetro, conferir se o painel de 3 mm assenta no rebaixo com folga de 0,3 mm por lado. Se apertar ou folgar, ajustar a folga em `cad/parametros.py` e regenerar.
3. **Peças reais.** Cortar `painel_frontal_tela` (gravar primeiro, cortar depois) e imprimir `moldura_display`. Parâmetros de laser e de impressão estão em `kit_minimo/LEIA-ME.txt`.
4. **Montagem com 4x M3x10 escareado + arruela + porca** nos furos alinhados (Ø3,5) do painel e da moldura, escareado 90° (detalhes: `kit_minimo/LEIA-ME.txt`).
5. **Fotos** do corte, da moldura impressa e do conjunto montado, salvas em `campo/prototipo/` (nomes em `campo/LEIA-ME.md`).

Para levar ao laboratório: [fabricacao/folha_fabricacao.pdf]({{repo_pasta}}/fabricacao/folha_fabricacao.pdf), 1 página com as duas peças, materiais e parâmetros.

### 5.2 Arquivos (DXF/SVG e STL)

@arquivos

### 5.3 Tempos e massas (estimativas do CAD)

Fonte: `fabricacao/LEIA-ME.txt`, texto integral no Apêndice C. Tempo e massa são estimativa por volume, com erro de cerca de 40%. As peças do kit mínimo levam "(kit)".

@tabela_fab

### 5.4 Pranchas das peças

@prancha laser

@prancha 3d

## 6. Etapa 05: Peças fabricadas, fotos do protótipo

![Foto do protótipo 1: painel frontal cortado e gravado a laser (tela simulada)](../campo/prototipo/laser.jpg)

![Foto do protótipo 2: moldura do display impressa em 3D](../campo/prototipo/impressao_3d.jpg)

![Foto do protótipo 3: unidade de leitura montada (painel frontal + moldura)](../campo/prototipo/montado.jpg)

![Foto do protótipo 4 (opcional): unidade de leitura no poste ou em bancada, ao lado do original](../campo/prototipo/no_poste.jpg)

## 7. Etapa 06: Antes e depois e ODS

@incluir textos/antes_depois.md

## 8. Etapa 06: Publicação no MakerWorld

Link da publicação: {{makerworld_link}}

| Item da rubrica | Onde está | Estado |
| --- | --- | --- |
| Título (até 60 caracteres) | `textos/makerworld.md` | texto pronto para colar |
| Descrição (PT e EN) | `textos/makerworld.md` | texto pronto para colar |
| Fotos reais do protótipo | `campo/prototipo/` | depende da fabricação (seção 6) |
| Arquivos (kit mínimo primeiro) | `fabricacao/kit_minimo/` e demais pastas (seção 5.2) | prontos no repositório |
| Crédito da peça baixada | `textos/makerworld.md` | pendente: autor e licença a verificar no navegador |
| Link no PDF | `campo/makerworld_link.txt` | pendente até a publicação |

Rascunho completo (título, descrição, tags, arquivos, instruções de impressão e corte, crédito e passo a passo): {{repo_pasta}}/textos/makerworld.md. Candidatos a peça baixada (bônus): {{repo_pasta}}/pesquisa/makerworld_bonus.md.

**Peça baixada (bônus):** nenhuma está integrada hoje. O crédito definitivo (nome da peça, autor, link, licença e função no módulo) entra na publicação e neste PDF.

## 9. Apêndice A: Energia

@incluir textos/energia.md

## 10. Apêndice B: CAPEX e OPEX

@incluir textos/capex.md

## 11. Links e Apêndice C

- Pasta do projeto: {{repo_pasta}}
- Kit mínimo: [fabricacao/kit_minimo]({{repo_pasta}}/fabricacao/kit_minimo)
- Impressão 3D: {{repo_pasta}}/fabricacao/impressao_3d
- Corte a laser: {{repo_pasta}}/fabricacao/laser
- CAD paramétrico (Python): {{repo_pasta}}/cad
- MVP do Zonari: {{mvp_url}}
- MakerWorld: {{makerworld_link}}
- API Olho Vivo (SPTrans): https://www.sptrans.com.br/desenvolvedores/

### Apêndice C: Especificação de fabricação (gerada pelo CAD)

@codigo fabricacao/LEIA-ME.txt
