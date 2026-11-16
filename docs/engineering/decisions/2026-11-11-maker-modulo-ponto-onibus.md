# Maker Lab: módulo no poste do ponto de ônibus de bairro

[DECIDIDO 2026-11-11]

**Contexto.** A disciplina pede um objeto real da cidade que não funciona bem, modelado em CAD (original e redesign), fabricado com 1 peça a laser e 1 impressa em 3D e publicado no MakerWorld. O Zonari trata de segurança de quem anda a pé em SP.

**Decisão.**
- Objeto: ponto de ônibus de bairro em SP, com só a placa da SPTrans presa no poste (sem abrigo, luz ou informação de chegada).
- Redesign [DECIDIDO 2026-11-11]: **duas unidades no mesmo poste**, sem obra civil, ligadas por cabo em eletroduto metálico.
  - Unidade superior (base a 2,4 m ou mais, fora do alcance de vandalismo): painel solar de ~3 W / 6 V a 23° (latitude de SP), caixa de eletrônica e bateria (ESP32, controlador solar, 18650), LED com PIR e espelho convexo Ø180 mm (18° para baixo, 25° de giro).
  - Unidade de leitura (centro da tela a ~1,50 m): só o e-ink de 7,5" com a previsão do Olho Vivo, em caixa reforçada, janela de policarbonato 6 mm (produção), parafusos antifurto, abraçadeira própria, sem bateria nem eletrônica exposta. Motivo: leitura confortável para baixa visão, idosos e cadeirantes (a faixa de altura da NBR 9050:2020 não foi confirmada; 1,50 m é valor de projeto, ESTIMATIVA).
  - Substitui o desenho anterior de uma caixa única a 2,2 m, que exigia olhar para cima. A pendência `2026-11-11-maker-altura-do-display.md` foi resolvida por esta decisão e o arquivo removido (padrão da pasta `pending/`).
- Solução passiva: sem app, sem QR, sem campanha.
- Antivandalismo na produção: policarbonato anti-impacto (6 mm na janela do display), parte eletrônica a 2,4 m ou mais, parafuso antifurto.
- Protótipo: MDF/acrílico de 3 mm (laser) e PETG/TPU (impressão 3D); display simulado, gravado a laser. Display funcional com ESP32 é upgrade opcional.
- Kit mínimo de fabricação [DECIDIDO 2026-11-11]: fabricar só `laser/painel_frontal_tela` (corte e gravação) e `impressao_3d/moldura_display`; juntos são o protótipo da unidade de leitura e cumprem a rubrica (1 laser + 1 impressa). O CAD completo (8 ou mais peças, ~62 h, estimativa) fica como arquivos opcionais.
- Correção técnica [DECIDIDO 2026-11-11]: o TP4056 aceita só 4,5-5,5 V; com painel de 6 V usa-se controlador solar CN3791 MPPT 6 V para Li-ion (alternativa CN3065).
- Diagnóstico apoiado em dados públicos e Street View, mais 3 fotos de campo de dia e 2 medidas (placa e poste). Sem visita noturna e sem entrevistas.
- Ligação com o Zonari [PROPOSTO]: hexágonos de maior atenção cruzados com pontos sem abrigo definem onde instalar primeiro. Não está implementada no app.
- ODS do projeto Maker: 11 (metas 11.2 e 11.7), 7 (7.2), 16 (16.1) e 5 (5.2). Os ODS do produto Zonari seguem 9 e 11 (`2026-11-11-ods-e-recorte-geografico.md`).

**Alternativas descartadas.**
- Placa de poste com QR code: frágil, exige conscientização do usuário e o QR adesivo malicioso (quishing) é vetor de golpe.
- Luminária de pedestre: CAPEX alto.
- Abrigo completo e painel comercial de previsão: obra, licitação e preço fora de escopo de protótipo.

## [DECIDIDO 2026-11-12] Revisão após campo

Visita ao ponto (R. Cardoso de Almeida, nº 414; folha da SPTrans de 14/05/2026; 2 totens fotografados). O histórico acima fica; onde houver conflito, vale esta seção.

- **Objeto: poste → totem.** O objeto real é um totem metálico independente (perfil retangular oco marrom, chumbado no piso), não "placa presa em poste cilíndrico Ø170". Seção 250 x 66 mm, altura 2.400 mm: **[DECIDIDO 2026-11-16] medido com trena pelo dono** (face larga = frontal, 250 mm; face estreita = profundidade, 66 mm; altura 2.400 mm). A estimativa anterior por foto (240 x 90 mm, lata de 473 ml como escala) errou a profundidade em 24 mm; a barra roscada passou de M6x130 para M6x110 e a faixa de profundidade suportada de 80-100 para 60-80 mm. Face frontal: folha de rotas de papel (1,35-1,85 m), ícone de cadeirante (~1,97 m), ícone de ônibus (~2,20 m). Linhas do ponto: 175P/10, 875A/10, 875P/10, 975A/10.
- **Problemas vistos:** adesivo arrancado sob o ícone, cola raspada, folha de papel vulnerável; um dos totens fica sob copa de árvore (sombra parcial no painel solar, não medida).
- **Fixação: abraçadeira bipartida + calço → cinta → sanduíche de chapas, sem furar.** O totem é patrimônio da SPTrans. Duas chapas a laser de 300 x 400 mm, um pouco mais largas que o totem, prensadas por 4 barras roscadas M6x110 (eram M6x130 com P estimado em 90 mm) que passam pelos lados (EVA antiderrapante 2 mm). Cinta/abraçadeira e calço descartados.
- **Unidade de leitura:** frente = **placa de rota** (MDF gravado a laser) que substitui a folha de papel que descasca; trás = chapa traseira com a caixa do e-ink 7,5", **tela na face traseira**, centro a 1,50 m (substitui "caixa na frente, na altura do poste"). Ícones oficiais livres.
- **Unidade superior: "base a ≥ 2,74 m / 2,4 m" → "chapéu" no topo do totem.** U invertido: chapa horizontal sobre o topo + 2 chapas verticais curtas (2,31-2,40 m, acima do ícone de ônibus), presas por barra roscada (travamento de pressão). Pilha de ~2,37 a 2,56 m com caixa eletrônica, LED+PIR, espelho Ø180 mm e painel solar a 23° como telhado. Na produção, 1 chapa de alumínio dobrada em U.
- **Kit mínimo: `painel_frontal_tela` + `moldura_display` → + `placa_rota` (laser) + teste de encaixe.** A chapa traseira não entra no kit. CAD completo: 7 STL, 8 peças de laser (~24 h, ~602 g; estimativas); impressão cai de ~128 h porque abraçadeira e calço saíram.
- **Protótipo fabricado: kit mínimo em tamanho real → MAQUETE 1:10 com totem encurtado [DECIDIDO 2026-11-12, mesmo dia, substitui o kit mínimo].** Escala 1:10 (medidas e espaçamentos reais x 0,1); o trecho do totem de 0,10 a 1,30 m é removido e marcado por um friso de "altura encurtada", sobre base de 60 x 40 x 3 mm (~138 mm de altura). Chapas a laser de **1,5 mm, "o mais fino disponível"** (acrílico, MDF ou papelão), pinos de arame Ø1 mm x 15 mm no lugar das barras M6. Duas saídas: monobloco `maquete_completa.stl` (~2 h 47 min, ~39 g) e kit de montagem (5 STL, ~2 h 10 min, ~33 g; 5 arquivos de laser, ~26 min). Ajustes fora de escala: chapas de 32 mm, texto >= 1,5 mm, pinos de 15 mm. A peça a laser e a 3D da rubrica são as da maquete. `fabricacao/kit_minimo/` foi removida; `impressao_3d/` e `laser/` ficam como arquivos de produção em tamanho real, não fabricados agora.
- **CAPEX:** abraçadeira, cinta e TPU saem; entram barras roscadas M6, porcas, arruelas, EVA e MDF da placa de rota (ESTIMATIVA, sem cotação).
- **[DECIDIDO 2026-11-16] Peça única fabricada.** A atividade oficial (itens 3 e 5.3) aceita fabricar com um só processo (impressão 3D ou laser) e basta ao menos uma peça fabricada. A única peça fabricada é a maquete 1:10 impressa em 3D, `maquete_completa.stl` (totem encurtado, redesign fundido, ~2 h 47 min, ~39 g, com suporte). Kit `*_maq`, chapas a laser da maquete, teste de encaixe e arquivos em tamanho real continuam gerados e publicados como arquivos de fabricação para reprodução, não fabricados. **Pendente:** imprimir a peça e fotografá-la. (Medição do totem com trena: feita em 2026-11-16.)

**Onde está no código.**
- `Entregaveis/Maker.Lab/CLAUDE.md`: mapa da pasta e fluxo parâmetros, CAD, fabricação, PDF.
- `Entregaveis/Maker.Lab/cad/`: CAD paramétrico; `Entregaveis/Maker.Lab/textos/`: balanço de energia, CAPEX e antes e depois; `Entregaveis/Maker.Lab/relatorio/`: gerador do PDF.
- Pendências: `docs/engineering/pending/2026-11-11-maker-*.md`.
