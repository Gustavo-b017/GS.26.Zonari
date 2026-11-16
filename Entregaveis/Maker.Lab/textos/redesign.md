# Redesign: tudo no totem, sem furar (placa de rota na frente, leitura atrás, chapéu no topo)

[DECIDIDO 2026-11-12, após visita de campo] O totem metálico da SPTrans é patrimônio público e não pode ser furado. O redesign usa **duas unidades presas ao próprio totem por pressão**, ligadas por cabo em eletroduto metálico:

- **Unidade de leitura** (centro da tela a ~1,50 m): "sanduíche" de duas chapas a laser de 300 x 400 mm, um pouco mais largas que o totem, prensadas por 4 barras roscadas M6 que passam pelos lados do totem. A chapa da **frente é a placa de rota** (MDF gravado a laser, z 1.350 a 1.750 mm), que substitui a folha de papel que descasca. A chapa de **trás** carrega a caixa do e-ink de 7,5", na face traseira. Os ícones oficiais da frente (cadeirante e ônibus) ficam livres.
- **Unidade superior** ("chapéu" em U invertido no topo): chapa horizontal apoiada no topo do totem (2.400 mm) e 2 chapas verticais curtas (2.310 a 2.400 mm, acima do ícone de ônibus), presas por barra roscada M6. Em cima: caixa de eletrônica e bateria, LED com PIR e espelho convexo, com o painel solar a 23° como "chapéu" contra a chuva. Pilha de 2.372 a 2.562 mm (espelho no ponto mais baixo).

## 1. Componentes

| Unidade | Componente | Função | Spec |
| --- | --- | --- | --- |
| Superior | Painel solar | Energia sem tomada | ~3 W / 6 V, inclinado 23° (latitude de SP), voltado ao norte |
| Superior | Caixa de eletrônica e bateria | Abriga ESP32, controlador solar e bateria | ESP32, controlador CN3791 MPPT 6 V (o TP4056 não aceita painel de 6 V; ver `energia.md`), 1-2 células 18650 |
| Superior | LED + sensor PIR | Luz só quando há gente | LED ~1 W; PIR HC-SR501; alojamento pendurado sob a aba do chapéu |
| Superior | Espelho convexo | Ver quem vem por trás/esquina | Ø180 mm, inclinado 18° para baixo, 25° de giro |
| Superior | Chapéu (chapa horizontal + 2 verticais) | Apoia a unidade no topo do totem | MDF 3 mm no protótipo; na produção, UMA chapa de alumínio dobrada em U |
| Leitura | Display e-ink | Previsão do próximo ônibus | 7,5" 800x480 (área visível 163 x 98 mm); dados da API Olho Vivo (SPTrans) |
| Leitura | Caixa reforçada | Protege o e-ink | Janela de policarbonato 6 mm (produção), parafusos antifurto |
| Leitura | Placa de rota (frente) | Identifica o ponto, durável | MDF 3 mm, 300 x 400 mm, gravado: ícone, nome do ponto e as 4 linhas (175P/10, 875A/10, 875P/10, 975A/10) |
| Leitura | Chapa traseira | Carrega a caixa do display | 300 x 400 mm, face traseira do totem; sem gravação |
| Ambas | Barra roscada M6x110 + porca + arruela larga + EVA 2 mm | Prende o sanduíche sem furar | 4 barras por unidade, a ±140 mm do eixo (fora da seção máxima do totem); EVA antiderrapante entre chapa e totem; porca antifurto na produção |
| Entre as duas | Cabo em eletroduto metálico (Ø20 mm) | Leva dados e energia ao e-ink | Pela face traseira, ao lado da caixa de leitura; só representado nos renders |

O CAD paramétrico (`cad/`) gera as peças de fabricação e os renders do original e do redesign. A cinta/abraçadeira e o calço do desenho de 2026-11-11 foram descartados: a barra roscada com EVA é o que prende.

## 2. Decisões de projeto

- **Por que passivo (sem app, sem QR, sem campanha).** Foi descartada a placa com QR code: é frágil, exige conscientização do usuário e o QR adesivo malicioso (quishing) é um vetor de golpe. A informação fica no totem, sem exigir celular.
- **Por que no totem existente, sem furar.** O totem já está em cada ponto e é da SPTrans: furar não é opção. Prensar duas chapas com barras que passam pelos lados evita obra, furo e licença. Faixa suportada: largura 220 a 260 mm e profundidade 60 a 80 mm (o aperto das porcas absorve a diferença; as chapas não mudam).
- **Por que a placa de rota na frente.** A folha de papel da SPTrans descasca (adesivo arrancado, cola raspada) e é vulnerável a chuva. A placa de MDF gravado ocupa o mesmo lugar (z 1,35 a 1,75 m), repete o nome do ponto e as linhas e deixa os ícones oficiais livres. Na produção, alumínio ou policarbonato.
- **Por que a tela fica atrás.** A frente é de quem espera o ônibus e já tem a placa de rota; a caixa do e-ink na face traseira não cobre folha nem ícone e fica protegida pela chapa.
- **Por que duas unidades.** Painel, bateria, LED e espelho precisam estar altos (acima do topo do totem, 2,4 m) para ficar fora do alcance de vandalismo e ver por cima de quem está na calçada. O display, para leitura confortável, fica com o centro a ~1,50 m (ESTIMATIVA de projeto; a faixa da NBR 9050 não foi confirmada, então o texto não cita norma). A unidade de leitura não guarda bateria nem eletrônica.
- **Por que e-ink.** Consome só na atualização, é legível sob sol direto e não tem backlight que atraia vandalismo ou ofusque. É o tipo de display usado em pilotos solares de pontos de ônibus em outras cidades (Sydney, Filadélfia/SEPTA, Dubai; links em `pesquisa/referencias_visuais.md`; fontes de fornecedor e imprensa setorial).
- **Por que 23°.** Latitude de SP (cerca de 23,5° S). Inclinação igual à latitude maximiza a geração anual de painel fixo voltado ao norte (CRESESB/SunData; slides de curso da USP citam 23° como ótimo para SP). Ajuda também a escorrer chuva e poeira. Observação de campo: um dos totens fica sob copa de árvore; ali o painel tem sombra parcial e a geração cai (efeito não medido; ver `energia.md`).
- **Por que PIR para a luz.** A luz fica apagada quase toda a noite (economia) e acende quando alguém chega.
- **Por que espelho.** O passageiro fica de frente para a rua e de costas para a calçada. O espelho convexo dá campo de visão amplo de quem se aproxima.
- **Como a segurança melhora (lógica).** Quem sabe que o ônibus chega em 12 min espera em local seguro e sai na hora: o tempo exposto cai. A conta está em `antes_depois.md`. Não há medição de campo do efeito: é argumento, não resultado.

## 3. Antivandalismo e materiais: produção x protótipo

| Item | Produção | Protótipo |
| --- | --- | --- |
| Chapéu do topo | Uma chapa de alumínio dobrada em U | MDF 3 mm cortado a laser (chapa horizontal + 2 verticais) |
| Placa de rota e chapa traseira | Alumínio ou policarbonato | MDF 3 mm gravado/cortado a laser |
| Carcaças | Policarbonato compacto anti-impacto 3 mm | PETG impresso em 3D |
| Janela da unidade de leitura | Policarbonato 6 mm | Painel frontal em MDF ou acrílico 3 mm (corte a laser) |
| Display | e-ink real com ESP32 | Simulado, gravado a laser no painel frontal (funcional é upgrade opcional) |
| Espelho | Espelho de segurança convexo Ø180 mm | Disco de acrílico espelhado |
| Fixação | Barra roscada M6 inox, porca antifurto, EVA | Barra roscada M6 comum, porcas e EVA |
| Parafusos | Antifurto (snake-eye/pino) | M3 e M6 comuns |
| Altura | Pilha da unidade superior de 2,37 a 2,56 m; centro da tela a ~1,50 m | Modelo/protótipo em bancada; não instalado em via pública |

## 4. Alternativas descartadas

| Alternativa | Por que foi descartada |
| --- | --- |
| Placa com QR code | Frágil; exige conscientização; QR adesivo malicioso (quishing); depende de celular e dados |
| Cinta/abraçadeira bipartida com calço (desenho de 2026-11-11) | Era para poste cilíndrico; o objeto real é um perfil retangular, e a cinta não segura sem furar |
| Furar o totem | Patrimônio da SPTrans |
| Luminária de pedestre | CAPEX alto, exige obra e rede elétrica |
| Abrigo novo completo | A prefeitura já executa 2 mil abrigos (2026); obra civil, licitação, concessionária; não cabe em protótipo |
| Painel comercial de previsão | Só 12 pontos piloto em SP; preço não encontrado |
| App ou QR para a previsão | Reintroduz o problema do QR e exige celular |

O que é fabricado é uma única peça: a maquete 1:10 do redesign, `maquete_completa.stl`, impressa em 3D (totem encurtado, tudo fundido, seção 5 do relatório). A atividade aceita um só processo de fabricação, e a equipe usa a impressão 3D. O kit de peças, as chapas a laser da maquete e os arquivos em tamanho real (incluindo a chapa traseira de 3 mm e a moldura do display) são arquivos de fabricação para reprodução, não fabricados.
