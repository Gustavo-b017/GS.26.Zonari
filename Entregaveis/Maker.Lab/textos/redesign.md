# Redesign: módulo solar com previsão, luz e espelho no poste

## 1. Componentes

| Componente | Função | Spec |
| --- | --- | --- |
| Painel solar | Energia sem tomada | ~3 W / 6 V, inclinado 23° (latitude de SP), voltado ao norte |
| Display e-ink | Previsão do próximo ônibus | 7,5" 800x480 (área visível 163 x 98 mm); dados da API Olho Vivo (SPTrans) |
| LED + sensor PIR | Luz só quando há gente | LED ~1 W; PIR HC-SR501 |
| Espelho convexo | Ver quem vem por trás/esquina | Ø180 mm, voltado para fora |
| Controle e energia | ESP32, carregador solar, bateria Li-ion 18650 | ver `energia.md` |
| Abraçadeira bipartida + calço | Fixa no poste sem obra | PETG impresso em 3D; calço em TPU compensa a diferença de diâmetro do poste; parafuso antifurto na produção |

O CAD paramétrico (`cad/`) gera as peças de fabricação e os renders do original e do redesign.

## 2. Decisões de projeto

- **Por que passivo (sem app, sem QR, sem campanha).** O dono descartou a placa de poste com QR code: é frágil, exige conscientização do usuário e o QR adesivo malicioso (quishing) é um vetor de golpe. A informação fica no poste, sem exigir celular.
- **Por que no poste existente.** O poste e a placa já estão em todo ponto. Prender o módulo nele evita obra civil, licença de calçada e prazo de licitação de abrigo.
- **Por que acima de 2,2 m.** Requisito antivandalismo do projeto (valor de projeto, não de norma): fora do alcance de quem está em pé. Tensão conhecida: o centro do display, para leitura confortável, ficaria em 1,20-1,50 m (ESTIMATIVA de projeto; o valor da NBR 9050 não foi confirmado). Com a base do módulo em 2,2 m, a leitura exige olhar para cima. Decisão em aberto, registrada em `docs/engineering/pending/`. Mitigação: fonte grande no e-ink, leitura por quem espera a poucos metros.
- **Por que e-ink.** Consome só na atualização, é legível sob sol direto e não tem backlight que atraia vandalismo ou ofusque. É o tipo de display usado em pilotos solares de pontos de ônibus em outras cidades (Sydney, Filadélfia/SEPTA, Dubai; links em `pesquisa/referencias_visuais.md`; fontes de fornecedor e imprensa setorial).
- **Por que 23°.** Latitude de SP (cerca de 23,5° S). Inclinação igual à latitude maximiza a geração anual de painel fixo voltado ao norte (CRESESB/SunData; slides de curso da USP citam 23° como ótimo para SP). Ajuda também a escorrer chuva e poeira.
- **Por que PIR para a luz.** A luz fica apagada quase toda a noite (economia de energia) e acende quando alguém chega.
- **Por que espelho.** O passageiro fica de frente para a rua e de costas para a calçada. O espelho convexo dá campo de visão amplo de quem se aproxima.
- **Como a segurança melhora (lógica).** Quem sabe que o ônibus chega em 12 min espera em local seguro e sai na hora: o tempo exposto cai. A conta está em `antes_depois.md`. Não há medição de campo do efeito: é argumento, não resultado.

## 3. Antivandalismo e materiais: produção x protótipo

| Item | Produção | Protótipo |
| --- | --- | --- |
| Carcaça e frente | Policarbonato compacto anti-impacto 3 mm | PETG impresso em 3D (calço em TPU) |
| Painel frontal do display | Policarbonato | MDF ou acrílico 3 mm (corte a laser) |
| Display | e-ink real com ESP32 | Simulado, gravado a laser no painel frontal (funcional é upgrade opcional) |
| Espelho | Espelho de segurança convexo Ø180 mm | Disco de acrílico espelhado |
| Parafusos | Antifurto (snake-eye/pino) | M3 e M5 comuns |
| Altura | Acima de 2,2 m | Modelo/protótipo em bancada; não instalado em via pública |

## 4. Alternativas descartadas

| Alternativa | Por que foi descartada |
| --- | --- |
| Placa de poste com QR code | Frágil; exige conscientização; QR adesivo malicioso (quishing); depende de celular e dados |
| Luminária de pedestre | CAPEX alto, exige obra e rede elétrica |
| Abrigo novo completo | A prefeitura já executa 2 mil abrigos (2026); obra civil, licitação, concessionária; não cabe em protótipo |
| Painel comercial de previsão | Só 12 pontos piloto em SP; preço não encontrado |
| App ou QR para a previsão | Reintroduz o problema do QR e exige celular |
