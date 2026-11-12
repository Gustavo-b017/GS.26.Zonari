# Maker Lab: módulo no poste do ponto de ônibus de bairro

[DECIDIDO 2026-11-11]

**Contexto.** A disciplina pede um objeto real da cidade que não funciona bem, modelado em CAD (original e redesign), fabricado com 1 peça a laser e 1 impressa em 3D e publicado no MakerWorld. O Zonari trata de segurança de quem anda a pé em SP.

**Decisão.**
- Objeto: ponto de ônibus de bairro em SP, com só a placa da SPTrans presa no poste (sem abrigo, luz ou informação de chegada).
- Redesign: módulo compacto fixado no poste existente, sem obra civil. Painel solar de ~3 W / 6 V a 23° (latitude de SP), display e-ink de 7,5" com a previsão do próximo ônibus pela API Olho Vivo, LED com sensor de presença PIR e espelho convexo de Ø180 mm.
- Solução passiva: sem app, sem QR, sem campanha.
- Antivandalismo na produção: policarbonato anti-impacto, instalação acima de 2,2 m, parafuso antifurto.
- Protótipo: MDF/acrílico de 3 mm (laser) e PETG/TPU (impressão 3D); display simulado, gravado a laser. Display funcional com ESP32 é upgrade opcional.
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
