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

**Onde está no código.**
- `Entregaveis/Maker.Lab/CLAUDE.md`: mapa da pasta e fluxo parâmetros, CAD, fabricação, PDF.
- `Entregaveis/Maker.Lab/cad/`: CAD paramétrico; `Entregaveis/Maker.Lab/textos/`: balanço de energia, CAPEX e antes e depois; `Entregaveis/Maker.Lab/relatorio/`: gerador do PDF.
- Pendências: `docs/engineering/pending/2026-11-11-maker-*.md`.
