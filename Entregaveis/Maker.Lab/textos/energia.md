# Balanço energético diário

Todos os valores de consumo são ESTIMATIVA de projeto (corrente típica de datasheet/uso do ESP32 e do e-ink; nenhuma medição em bancada). A irradiação de SP é ESTIMATIVA (a consulta ao SunData/CRESESB não foi concluída; conferir em https://cresesb.cepel.br/sundata/ com lat -23,55 e lon -46,63, plano inclinado 23°).

## 1. Premissas

| Premissa | Valor | Origem |
| --- | --- | --- |
| Ciclo de atualização | acorda a cada 60 s | `pesquisa/olho_vivo.md` (intervalo mínimo sugerido 30 s) |
| Conexão | Wi-Fi (cenário A) ou LTE (cenário B) | ver `capex.md` |
| Tensão média da bateria | 3,7 V | Li-ion 18650 |
| ESP32 + Wi-Fi + HTTPS por ciclo | ~3 s a ~150 mA | ESTIMATIVA |
| Atualização parcial do e-ink | ~1,5 s a ~35 mA | ESTIMATIVA (Waveshare 7,5") |
| Sono profundo (ESP32 + PIR + e-ink parado) | ~0,1 mA | ESTIMATIVA |
| LTE (SIM7600) por ciclo | ~5 s a ~250 mA + ~15 mA no resto do minuto | ESTIMATIVA |
| LED 1 W + driver | ~1,2 W | ESTIMATIVA (eficiência ~85%) |
| Horas de LED aceso por noite | 2 h (cenário base); 4 h (pessimista) | ESTIMATIVA: PIR acende ~30 s por chegada |
| Refresh completo do e-ink (anti-ghosting) | 1 por hora, ~4 s | ESTIMATIVA; desprezível (~1 mAh/dia) |
| Perdas do painel (temperatura, sujeira, carga) | 30% | ESTIMATIVA |
| Sombra parcial (totem sob copa de árvore, visto em campo em 2026-11-12) | não incluída nas perdas de 30% | pior caso a medir; um dos 2 totens visitados está nessa situação |

## 2. Consumo por dia

**Cenário A (Wi-Fi).** Por ciclo: 3 s x 150 mA = 450 mA·s; e-ink 1,5 s x 35 mA = 52 mA·s; sono 55,5 s x 0,1 mA = 6 mA·s. Total 508 mA·s = 0,141 mAh. Por dia: 1.440 ciclos x 0,141 = 203 mAh, ou 0,75 Wh a 3,7 V.

**Cenário B (LTE).** Por ciclo: 5 s x 250 mA = 1.250 mA·s; 55 s x 15 mA = 825 mA·s; e-ink e ESP32 ~60 mA·s. Total ~2.135 mA·s = 0,59 mAh. Por dia: ~855 mAh, ou ~3,2 Wh.

**LED:** 1,2 W x 2 h = 2,4 Wh (cenário base) ou 4,8 Wh (4 h).

| Cenário | Comunicação | LED | Total/dia |
| --- | --- | --- | --- |
| A, base | 0,75 Wh | 2,4 Wh | 3,2 Wh |
| B, base | 3,2 Wh | 2,4 Wh | 5,6 Wh |
| B, pessimista | 3,2 Wh | 4,8 Wh | 8,0 Wh |

## 3. Geração por dia (painel 3 W)

Energia = 3 W x HSP x 0,70 (perdas de 30%).

| Condição | HSP (h/dia) | Origem | Geração |
| --- | --- | --- | --- |
| Média anual | 4,3 | ESTIMATIVA, ordem de grandeza para SP a 23°; conferir no SunData | 9,0 Wh |
| Inverno (jun-jul) | 3,5 | ESTIMATIVA | 7,4 Wh |
| Dia nublado/chuvoso | 1,2 | ESTIMATIVA | 2,5 Wh |

## 4. Bateria e autonomia

Duas células 18650 em paralelo, capacidade real ~2.500 mAh cada (os anúncios dizem 3.000-3.800 mAh; a loja Usinainfo mediu 1.400 mAh em um modelo de 3.800 mAh, ver `capex.md`) = 5.000 mAh x 3,7 V = 18,5 Wh. Uso de 80% da capacidade = 14,8 Wh.

| Cenário | Sem sol nenhum | Sequência de dias nublados (déficit líquido/dia) |
| --- | --- | --- |
| A, base (3,2 Wh) | 4,6 dias | 3,2 - 2,5 = 0,7 Wh/dia: mais de 20 dias |
| B, base (5,6 Wh) | 2,6 dias | 5,6 - 2,5 = 3,1 Wh/dia: ~4,8 dias |
| B, pessimista (8,0 Wh) | 1,9 dia | 8,0 - 2,5 = 5,5 Wh/dia: ~2,7 dias |

## 5. Conclusão

- **Média e inverno:** 3 W basta nos cenários A e B base (geração 7,4-9,0 Wh contra 3,2-5,6 Wh). A margem no inverno do cenário B base é 1,3x, apertada.
- **Cenário A (Wi-Fi):** 3 W sobra, inclusive em dias nublados.
- **Cenário B (LTE) com LED por 4 h:** 3 W não basta (8,0 Wh contra 7,4 Wh no inverno). Recomendação para a produção com LTE: **painel de 5 W / 6 V (geração média 15 Wh, inverno 12 Wh, nublado 4,2 Wh) e 2 células 18650**, ou reduzir o LED (menos horas, 0,5 W) e atualizar a cada 120 s fora do horário de pico.
- O painel de 5 W (referência: 270 x 170 mm no Usinainfo, `capex.md`) é maior que a caixa do protótipo (200 mm de largura). Na produção a cunha solar precisa de beiral maior (o chapéu do topo cobre 270 x 172 mm no protótipo). O protótipo mantém ~3 W.
- Cuidado de eletrônica [DECIDIDO 2026-11-11]: o TP4056 aceita só 4,5-5,5 V de entrada, e um painel de 6 V em circuito aberto passa disso (daria para queimá-lo). Por isso o projeto usa **controlador solar para uma célula Li-ion: CN3791 MPPT 6 V** (alternativa: CN3065), no lugar do TP4056. O CN3791 carrega só 1 célula (ou 2 em paralelo, que contam como 1) e não serve para LiFePO4 nem para pacote em série. Fica na caixa da unidade superior, no topo do totem (ver `redesign.md`).
- **Sombra:** um dos totens fica sob copa de árvore. Com sombra parcial no painel, a geração cai além dos 30% assumidos (valor não medido); nesses pontos vale o painel de 5 W ou o cenário Wi-Fi com LED reduzido. O painel fica no alto do totem (a partir de ~2,4 m), o que ajuda a sair da sombra baixa, mas não da copa.
- Esses números devem ser medidos em bancada com um multímetro (corrente média em sono, em atualização e com LED) antes de dimensionar a produção.
