# {{titulo}}

## 1. Resumo e mapa da rubrica

**Cidadão afetado e problema.** Quem espera ônibus em ponto de bairro de São Paulo que só tem o totem da SPTrans com uma folha de rotas de papel: sem previsão de chegada, sem luz e sem ver quem se aproxima por trás. Idosos, pessoas com baixa visão, cadeirantes e mulheres que esperam à noite são os mais afetados (seção 2).

**Solução.** Duas unidades presas ao totem existente **sem furar** (o totem é patrimônio da SPTrans), por sanduíches de chapas a laser prensados com barras roscadas M6, ligadas por cabo em eletroduto metálico. A **unidade de leitura** tem na frente uma **placa de rota** durável (MDF gravado a laser, no lugar da folha de papel que descasca) e, atrás, o e-ink de 7,5" com a previsão do próximo ônibus (API Olho Vivo, SPTrans), centro da tela a ~1,50 m. A **unidade superior** é um "chapéu" no topo do totem (acima de 2,37 m, fora do alcance de vandalismo) com painel solar a 23°, caixa de eletrônica e bateria, LED com sensor de presença e espelho convexo de Ø180 mm. A solução é passiva: sem app, sem QR code.

**Evidência.** CAD do original e do redesign (seções 3 e 4), maquete 1:10 do redesign em 3D, em peça única (arquivo `maquete_completa.stl`) (seções 5 e 6), antes e depois com ODS (seção 7) e publicação no MakerWorld (seção 8). O módulo é a parte física do Zonari, app de mapa de risco por hexágono H3 para quem anda a pé em SP.

**Mapa da rubrica para as seções deste PDF**

| Etapa | Critério da rubrica (pontos) | O que o enunciado pede | Seção | Pág. |
| --- | --- | --- | --- | --- |
| 01 e 02 Escolher, observar e medir | Diagnóstico do original (2,0) | Fotos no local, medidas em croqui, quem é afetado | 2. Diagnóstico do original | {{pg2}} |
| 03 Modelar o original | Modelo do original (2,0) | CAD simplificado ao que importa | 3. Modelo do original em CAD | {{pg3}} |
| 04 Redesenhar | Modelo do redesign (3,0) | Versão melhorada em CAD, lado a lado com o original | 4. Modelo do redesign em CAD, lado a lado | {{pg4}} |
| 05 Fabricar | Peças fabricadas (3,0) | Ao menos 1 peça por laser ou 3D (um processo basta), arquivos e fotos | 5. Peças fabricadas: arquivos; 6. Peças fabricadas: fotos | {{pg5}} e {{pg6}} |
| 06 Comparar e publicar | Antes e depois e ODS (2,0) | O que falhava, o que mudou, ganho, ODS | 7. Antes e depois e ODS | {{pg7}} |
| 06 Comparar e publicar | Publicação no MakerWorld (1,5) | Título, descrição, fotos, arquivos, crédito da peça baixada, link no PDF | 8. Publicação no MakerWorld | {{pg8}} |
| Entrega | Organização do PDF (0,5) | Seções do enunciado e links clicáveis | Este mapa, sumário e seção 11 | {{pg11}} |
| Bônus | Peça baixada integrada (+0,5) | Função real no projeto, creditada com link | 8. Publicação no MakerWorld (crédito) | {{pg8}} |

Apoio ao redesign: Apêndice A (energia, seção 9), Apêndice B (CAPEX e OPEX, seção 10) e Apêndice C (especificação de fabricação).

**Links**

- Pasta com CAD, arquivos de fabricação, fotos e textos: {{repo_pasta}}
- Maquete 1:10 (peça fabricada `maquete_completa.stl`): [fabricacao/maquete]({{repo_pasta}}/fabricacao/maquete)
- Protótipo virtual online (público, sem login): {{proto_url}}
- MakerWorld: {{makerworld_link}}
- App Zonari (MVP hospedado, plataforma de que o totem faz parte): {{mvp_url}}
- Repositório: {{repo_url}}

## 2. Etapas 01 e 02: Diagnóstico do original

Fotos no local, medidas em croqui e quem é afetado (rubrica Diagnóstico).

![Foto de campo 1: o totem de ônibus de longe, R. Cardoso de Almeida (2026-11-12)](../campo/ponto_longe.jpg)

![Foto de campo 2: a folha de rotas de papel de perto](../campo/folha_rotas.jpg)

![Foto de campo 3: a base do totem chumbada no piso](../campo/fixacao_totem.jpg)

![Foto de campo 4: lata de energético de 473 ml (Ø66) encostada no totem (primeira estimativa; a medida final vem da trena)](../campo/escala_lata.jpg)

![Foto de campo 5: adesivo arrancado e cola raspada na face do totem](../campo/adesivo_arrancado.jpg)

![Foto de campo 6: trena na face larga (frontal) do totem, 250 mm (2026-11-16)](../campo/trena_face_frontal.png)

![Foto de campo 7: trena na face estreita do totem, 66 mm](../campo/trena_face_estreita.png)

![Foto de campo 8: trena na altura do totem, 2.400 mm](../campo/trena_altura.png)

![Croqui cotado do original (gerado do CAD; medidas do totem em mm, medidas com trena em 2026-11-16)](../renders/cotas_original.png)

@incluir textos/diagnostico.md

## 3. Etapa 03: Modelo do original em CAD

O original foi simplificado ao que importa: o **totem retangular oco** (250 x 66 mm, altura 2.400 mm, chumbado no piso), a folha de rotas de papel (z 1,35 a 1,85 m) e os ícones de cadeirante (centro ~1,97 m) e de ônibus (centro ~2,20 m). As três medidas do totem foram **tiradas com trena em 2026-11-16** (fotos 6 a 8): face larga (frontal, onde ficam a folha, os ícones e o adesivo arrancado) 250 mm, face estreita 66 mm e altura 2.400 mm. A estimativa anterior por foto, com a lata de 473 ml como escala, dava 240 x 90 mm: a trena corrigiu a profundidade em 24 mm. Posição da folha e dos ícones segue ESTIMATIVA por foto. O modelo é paramétrico (`cad/parametros.py`, `TOTEM_L/P/A`): trocando o valor, o CAD, os renders e os arquivos de fabricação se regeneram (seção 2).

![Modelo do original em CAD](../renders/original.png)

## 4. Etapa 04: Modelo do redesign em CAD, lado a lado com o original

A imagem abaixo põe o original (esquerda) e o redesign (direita) na mesma escala.

![Original (esquerda) e redesign (direita) lado a lado](../renders/lado_a_lado.png)

![Modelo do redesign em CAD](../renders/redesign.png)

![Croqui cotado do redesign (alturas em mm)](../renders/cotas_redesign.png)

![Vista explodida do redesign](../renders/explodida.png)

![Redesign visto por trás: caixa do e-ink na chapa traseira e eletroduto](../renders/redesign_traseira.png)

@incluir textos/redesign.md

## 5. Etapa 05: Peças fabricadas, arquivos de fabricação

[DECIDIDO 2026-11-16] **A única peça fabricada é a maquete 1:10 do redesign, impressa em 3D numa peça só: `maquete_completa.stl`.** A atividade permite fabricar o protótipo com um único processo (impressão 3D ou corte a laser) e exige ao menos uma peça fabricada (itens 3 e 5.3 do enunciado); a equipe usa a impressão 3D. Medidas e espaçamentos reais x 0,1. O totem é **encurtado**: o trecho de 0,10 a 1,30 m é removido e marcado por um friso de "altura encurtada"; sobra um toco sobre uma base de 60 x 40 x 3 mm, com ~140 mm de altura. Do sanduíche para cima tudo está em escala e com as distâncias reais (centro da tela a 30 mm da base). A peça sai com todo o redesign fundido (chapas, display, eletrônica, LED e espelho), com suporte, ~2 h 47 min e ~39 g.

Os demais arquivos são **arquivos de fabricação para reprodução, não fabricados nesta entrega**: o kit de montagem da maquete (5 STL `*_maq`), as chapas a laser de 1,5 mm, o teste de encaixe e os arquivos em tamanho real (STL e DXF/SVG, 7 e 8 peças; ~24 h e ~602 g; estimativas). **Ajustes fora de escala** (limite de máquina): chapas de 32 mm de largura (real 30 mm), texto da placa de rota com altura >= 1,5 mm e pinos de 15 mm. Pasta da maquete no GitHub: [fabricacao/maquete]({{repo_pasta}}/fabricacao/maquete).

![Maquete 1:10 montada](../renders/maquete_montada.png)

![Maquete 1:10: vista explodida](../renders/maquete_explodida.png)

![Kit de montagem opcional da maquete (peças 3D e chapas; não fabricado)](../renders/maquete_kit.png)

### 5.1 Procedimento de fabricação

1. **Imprimir** `maquete_completa.stl` em 3D (PETG ou PLA, 0,12 mm, bico 0,4, 2 perímetros), **com suporte**. A peça já vem montada: não há colagem nem pinos.
2. **Conferir** ícones livres, placa de rota na zona da folha e conjunto superior acima dos ícones; **fotografar** em `campo/prototipo/maquete_completa.jpg` (nomes em `campo/LEIA-ME.md`). [DECIDIDO 2026-11-17] A impressão pelo aluno foi dispensada pelo professor; a foto é opcional e o protótipo virtual (seção 6.1) a substitui no PDF.

Montagem opcional do kit (só para quem reproduzir; não fabricada): teste de encaixe `teste_encaixe_maq`, chapas a laser, colar display, LED/PIR, eletrônica e espelho, encaixar as chapas verticais no chapéu e passar 8 pinos de arame Ø1 mm.

Parâmetros de impressão (e do kit opcional): `fabricacao/maquete/LEIA-ME.txt`. Folha de 1 página da maquete: [fabricacao/folha_fabricacao.pdf]({{repo_pasta}}/fabricacao/folha_fabricacao.pdf).

### 5.2 Arquivos (DXF/SVG e STL)

@arquivos

### 5.3 Tempos e massas (estimativas do CAD)

Fonte: `fabricacao/maquete/LEIA-ME.txt` (maquete: só `maquete_completa` é fabricada) e `fabricacao/LEIA-ME.txt` (produção em tamanho real, marcada), texto integral no Apêndice C. Tempo e massa são estimativa por volume, com erro de cerca de 40%.

@tabela_fab

### 5.4 Pranchas dos arquivos da maquete (peça fabricada e opcionais)

@prancha laser

@prancha 3d

## 6. Etapa 05: Peças fabricadas, fotos do protótipo

![Maquete 1:10 (peça maquete_completa): foto da peça impressa ou, sem foto, o protótipo virtual (frente com a placa de rota, trás com o display e vista diagonal)](../campo/prototipo/maquete_completa.jpg|../prototipo_virtual/prints/01_frente_placa.png|../prototipo_virtual/prints/02_tras_tela.png|../prototipo_virtual/prints/04_diagonal.png)

### 6.1 Protótipo virtual colorido

[DECIDIDO 2026-11-17] **A impressão pelo aluno foi dispensada pelo professor (2026-11-17): a entrega é o arquivo `maquete_completa.stl`; o Maker Lab imprime conforme a disponibilidade.** Por isso o aluno não imprime nem fotografa a peça. Para mostrar o projeto funcionando sem impressão, o CAD gera a mesma maquete 1:10 com as peças separadas e coloridas, e uma página 3D interativa a exibe: **prototipo_virtual/prototipo_virtual.html** (abre por duplo clique, offline, sem servidor; funciona no celular e no computador). **Cópia hospedada, pública e sem login:** {{proto_url}}

A página gira e dá zoom no modelo, tem atalhos de câmera (frente, trás, topo, diagonal) e uma legenda: cada peça tem sua cor e função, e o toque a isola. Cinza e marrom são a infraestrutura que já existe (totem, base, ícones); as demais cores são as peças novas do redesign. Na frente, a placa de rota traz o texto gravado do CAD; atrás, o display e-ink simula as 4 linhas reais da folha da SPTrans (intervalos da folha, contagem regressiva, "CHEGANDO" no zero, flash de refresh e velocidade 1x/10x/60x). O LED acende por ~30 s ao simular a chegada de alguém (PIR). É simulação: não há firmware. Prints em celular (390 x 844): topo com o chapéu, legenda das peças e uma peça isolada.

![Protótipo virtual: topo (chapéu), legenda das peças e o painel solar isolado](../prototipo_virtual/prints/03_topo_chapeu.png+../prototipo_virtual/prints/05_legenda.png+../prototipo_virtual/prints/06_peca_isolada.png)

## 7. Etapa 06: Antes e depois e ODS

@incluir textos/antes_depois.md

## 8. Etapa 06: Publicação no MakerWorld

Link da publicação: {{makerworld_link}}

| Item da rubrica | Onde está | Estado |
| --- | --- | --- |
| Título (até 60 caracteres) | `textos/makerworld.md` | texto pronto para colar |
| Descrição (PT e EN) | `textos/makerworld.md` | texto pronto para colar |
| Fotos reais da maquete | `campo/prototipo/` | foto da peça impressa, se existir, ou o protótipo virtual (seção 6.1) |
| Arquivos (maquete primeiro, produção depois) | `fabricacao/maquete/` e demais pastas (seção 5.2) | prontos no repositório |
| Crédito da peça baixada | `textos/makerworld.md` | pendente: autor e licença a verificar no navegador |
| Link no PDF | `campo/makerworld_link.txt` | publicado; em verificação no MakerWorld em 18/11 |

Rascunho completo (título, descrição, tags, arquivos, instruções de impressão e corte, crédito e passo a passo): {{repo_pasta}}/textos/makerworld.md. Candidatos a peça baixada (bônus): {{repo_pasta}}/pesquisa/makerworld_bonus.md.

**Peça baixada (bônus):** nenhuma está integrada hoje. O crédito definitivo (nome da peça, autor, link, licença e função no módulo) entra na publicação e neste PDF.

## 9. Apêndice A: Energia

@incluir textos/energia.md

## 10. Apêndice B: CAPEX e OPEX

@incluir textos/capex.md

## 11. Links e Apêndice C

- Pasta do projeto: {{repo_pasta}}
- Maquete 1:10 (peça fabricada `maquete_completa.stl`): [fabricacao/maquete]({{repo_pasta}}/fabricacao/maquete)
- Impressão 3D (produção, tamanho real, não fabricada): {{repo_pasta}}/fabricacao/impressao_3d
- Corte a laser (produção, tamanho real, não fabricada): {{repo_pasta}}/fabricacao/laser
- CAD paramétrico (Python): {{repo_pasta}}/cad
- MVP do Zonari: {{mvp_url}}
- MakerWorld: {{makerworld_link}}
- API Olho Vivo (SPTrans): https://www.sptrans.com.br/desenvolvedores/

### Apêndice C: Especificação de fabricação (gerada pelo CAD)

@codigo fabricacao/maquete/LEIA-ME.txt

### Apêndice C.2: Produção em tamanho real (não fabricada)

@codigo fabricacao/LEIA-ME.txt
