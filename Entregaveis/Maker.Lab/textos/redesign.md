# Redesign: duas unidades no mesmo poste (leitura a 1,50 m e eletrônica no alto)

[DECIDIDO 2026-11-11] O redesign são **duas unidades presas ao mesmo poste**, ligadas por cabo em eletroduto metálico:

- **Unidade superior** (a partir de 2,74 m; o espelho é o ponto mais baixo): painel solar, caixa de eletrônica e bateria, LED com PIR e espelho convexo. Fora do alcance de vandalismo.
- **Unidade de leitura** (centro da tela a ~1,50 m): só o e-ink de 7,5" em caixa reforçada, sem bateria nem eletrônica exposta. Motivo: leitura confortável para todos, inclusive baixa visão, idosos e cadeirantes.

## 1. Componentes

| Unidade | Componente | Função | Spec |
| --- | --- | --- | --- |
| Superior | Painel solar | Energia sem tomada | ~3 W / 6 V, inclinado 23° (latitude de SP), voltado ao norte |
| Superior | Caixa de eletrônica e bateria | Abriga ESP32, controlador solar e bateria | ESP32, controlador solar CN3791 MPPT 6 V (o TP4056 não aceita painel de 6 V; ver `energia.md`), 1-2 células 18650 |
| Superior | LED + sensor PIR | Luz só quando há gente | LED ~1 W; PIR HC-SR501 |
| Superior | Espelho convexo | Ver quem vem por trás/esquina | Ø180 mm, inclinado 18° para baixo, 25° de giro |
| Leitura | Display e-ink | Previsão do próximo ônibus | 7,5" 800x480 (área visível 163 x 98 mm); dados da API Olho Vivo (SPTrans) |
| Leitura | Caixa reforçada | Protege o e-ink | Janela de policarbonato 6 mm (produção), parafusos antifurto, abraçadeira própria |
| Ambas | Abraçadeira bipartida + calço | Fixa no poste sem obra | PETG impresso em 3D; calço em TPU compensa a diferença de diâmetro do poste; parafuso antifurto na produção |
| Entre as duas | Cabo em eletroduto metálico | Leva dados e energia ao e-ink | Eletroduto metálico contra corte e vandalismo |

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
- **Por que duas unidades.** Painel, bateria, LED e espelho precisam estar altos (a partir de 2,74 m: valor de projeto, não de norma) para ficar fora do alcance de vandalismo e ver por cima de quem está na calçada. Já o display, para leitura confortável, fica com o centro a ~1,50 m (ESTIMATIVA de projeto; a faixa exata da NBR 9050:2020 não foi confirmada, então o texto não cita norma). Separar resolve as duas coisas: a unidade de leitura baixa não guarda bateria nem eletrônica, só a tela atrás de policarbonato de 6 mm (produção) com parafusos antifurto, e quem tem baixa visão, é idoso ou cadeirante lê sem olhar para cima. Antes (uma única caixa com a tela no alto) a leitura exigia olhar para cima. Decisão do dono; a pendência de altura foi resolvida.
- **Por que e-ink.** Consome só na atualização, é legível sob sol direto e não tem backlight que atraia vandalismo ou ofusque. É o tipo de display usado em pilotos solares de pontos de ônibus em outras cidades (Sydney, Filadélfia/SEPTA, Dubai; links em `pesquisa/referencias_visuais.md`; fontes de fornecedor e imprensa setorial).
- **Por que 23°.** Latitude de SP (cerca de 23,5° S). Inclinação igual à latitude maximiza a geração anual de painel fixo voltado ao norte (CRESESB/SunData; slides de curso da USP citam 23° como ótimo para SP). Ajuda também a escorrer chuva e poeira.
- **Por que PIR para a luz.** A luz fica apagada quase toda a noite (economia de energia) e acende quando alguém chega.
- **Por que espelho.** O passageiro fica de frente para a rua e de costas para a calçada. O espelho convexo dá campo de visão amplo de quem se aproxima.
- **Como a segurança melhora (lógica).** Quem sabe que o ônibus chega em 12 min espera em local seguro e sai na hora: o tempo exposto cai. A conta está em `antes_depois.md`. Não há medição de campo do efeito: é argumento, não resultado.

## 3. Antivandalismo e materiais: produção x protótipo

| Item | Produção | Protótipo |
| --- | --- | --- |
| Carcaça e frente | Policarbonato compacto anti-impacto 3 mm | PETG impresso em 3D (calço em TPU) |
| Janela da unidade de leitura | Policarbonato 6 mm | Painel frontal em MDF ou acrílico 3 mm (corte a laser) |
| Display | e-ink real com ESP32 | Simulado, gravado a laser no painel frontal (funcional é upgrade opcional) |
| Espelho | Espelho de segurança convexo Ø180 mm | Disco de acrílico espelhado |
| Parafusos | Antifurto (snake-eye/pino) | M3 e M5 comuns |
| Altura | Unidade superior a partir de 2,74 m; centro da tela a ~1,50 m | Modelo/protótipo em bancada; não instalado em via pública |

## 4. Alternativas descartadas

| Alternativa | Por que foi descartada |
| --- | --- |
| Placa de poste com QR code | Frágil; exige conscientização; QR adesivo malicioso (quishing); depende de celular e dados |
| Luminária de pedestre | CAPEX alto, exige obra e rede elétrica |
| Abrigo novo completo | A prefeitura já executa 2 mil abrigos (2026); obra civil, licitação, concessionária; não cabe em protótipo |
| Painel comercial de previsão | Só 12 pontos piloto em SP; preço não encontrado |
| App ou QR para a previsão | Reintroduz o problema do QR e exige celular |

## 5. O que é fabricado agora (kit mínimo)

[DECIDIDO 2026-11-11] Fabricar agora só duas peças, que juntas formam o protótipo da **unidade de leitura** e cumprem a rubrica (1 peça a laser + 1 impressa em 3D):

- **Laser:** `painel_frontal_tela` (corte e gravação; simula a tela e-ink).
- **Impressão 3D:** `moldura_display` (~1 h 37 min, ~41 g, ESTIMATIVA por volume, ±40%; `fabricacao/LEIA-ME.txt`).

O CAD completo (9 STL e 4 peças de laser, ~128 h de impressão no total, ESTIMATIVA) fica nos arquivos de `fabricacao/` como material disponível e opcional, publicado no MakerWorld junto com o kit mínimo. Render do kit: `renders/kit_minimo.png`.
