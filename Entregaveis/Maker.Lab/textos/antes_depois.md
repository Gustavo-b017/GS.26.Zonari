# Antes e depois, ODS e ligação com o Zonari

## 1. Tabela antes x depois

| Critério | Antes (totem com folha de papel) | Depois (módulo no totem) |
| --- | --- | --- |
| Informação | Nenhuma de chegada; só a folha de rotas de papel | Próximos ônibus e minutos de espera no e-ink (API Olho Vivo); sem dado, mostra "sem dados" com a hora da última atualização |
| Identificação e rotas | Folha de papel colada (R. Cardoso de Almeida, nº 414): descasca, cola raspada e adesivo arrancado vistos em campo (2026-11-12), vulnerável a chuva | **Placa de rota durável** em MDF gravado a laser (alumínio ou policarbonato na produção), mesmo lugar (1,35 a 1,75 m), com nome do ponto e as 4 linhas; ícones oficiais intactos |
| Iluminação | Sem luz própria; depende de poste de rua | LED com sensor de presença, alimentado por painel solar |
| Visibilidade de trás/esquina | Passageiro de costas para a calçada, sem ver quem chega | Espelho convexo Ø180 mm voltado para fora (unidade superior) |
| Altura de leitura | Não se aplica (sem tela) | Tela com centro a ~1,50 m em unidade própria, legível para baixa visão, idosos e cadeirantes (altura ESTIMATIVA de projeto) |
| Tempo exposto (estimativa) | Espera inteira no ponto (média SP 24 min, zona leste 27 min) | Menos tempo no ponto: a pessoa chega perto da hora do ônibus (conta abaixo) |
| Energia | Não usa | Autônomo: painel solar de ~3 W, controlador CN3791 e bateria na unidade superior (`energia.md`) |
| Obra necessária | Nenhuma | Nenhuma obra civil e nenhum furo no totem: 2 sanduíches de chapas prensados por barras roscadas M6, ligados por cabo em eletroduto; instalação em horas (ESTIMATIVA, não testada em campo) |
| Exige celular/app/QR | Para saber a chegada, sim (app Olho Vivo) | Não: informação passiva |

## 2. A conta do tempo exposto (ESTIMATIVA, não é medição)

- Antes: sem previsão, a pessoa chega ao ponto e espera o tempo médio de 24 min (Rede Nossa São Paulo, 2024; zona leste 27 min).
- Depois, cenário favorável: a pessoa vê a previsão ao chegar, espera em um lugar mais seguro por perto (loja aberta, esquina movimentada) e fica no ponto só os últimos 3 min (suposição). Redução: 24 - 3 = 21 min (-88%). Vale só para quem tem um lugar melhor onde esperar.
- Depois, cenário conservador: a previsão aparece só depois que a pessoa já está no ponto e ela não tem onde esperar. Redução de tempo: 0 min. O ganho é de informação, não de tempo.
- O efeito real exige medição de campo, que este trabalho não fez. A faixa para a banca é de 0 a ~21 min por viagem.
- A exposição ao risco não cai a zero: a luz com PIR e o espelho atuam durante o tempo que a pessoa ainda fica no ponto.

## 3. ODS e metas

| ODS | Meta | Como o projeto contribui |
| --- | --- | --- |
| 11 Cidades e comunidades sustentáveis | 11.2 (acesso a transporte seguro, acessível e sustentável, com atenção a mulheres, idosos e pessoas com deficiência) | Informação de chegada e luz em ponto sem abrigo; atende quem não tem celular |
| 11 | 11.7 (espaços públicos seguros e inclusivos, em particular para mulheres, crianças, idosos e pessoas com deficiência) | Luz sob demanda e visibilidade de quem se aproxima no espaço de espera |
| 7 Energia limpa e acessível | 7.2 (aumentar a participação de energias renováveis) | Funciona só com energia solar, sem ligação à rede |
| 16 Paz, justiça e instituições eficazes | 16.1 (reduzir significativamente todas as formas de violência) | Menos tempo exposto e mais visibilidade do entorno reduzem a oportunidade de violência no ponto (argumento; sem medição) |
| 5 Igualdade de gênero | 5.2 (eliminar a violência contra mulheres e meninas nas esferas pública e privada) | O público mais exposto ao assédio e à violência no deslocamento é feminino (dados em `diagnostico.md`) |

Relação com o ODS já declarado do Zonari (ODS 11.7 e 9): o módulo estende 11.7 do digital (mapa de atenção) para o físico (objeto no espaço público).

## 4. Ligação com o Zonari

- **Tipo:** [PROPOSTO] ligação opcional, por dado (sem evento em tempo real). Origem: hexágonos H3 de maior nível de atenção no Zonari (BOs da SSP-SP + relatos de moradores). Destino: lista de pontos de ônibus sem abrigo (base GeoSampa de pontos).
- **Uso:** priorizar **onde instalar primeiro**. Cruzar os hexágonos de maior atenção com os pontos sem abrigo dá a lista de instalação para prefeitura/SPTrans, com argumento baseado em dado.
- **Sem a ligação:** o módulo funciona sozinho em qualquer ponto (informação, luz, espelho). Sem o Zonari, a prioridade é decidida por outro critério.
- **Dependências:** base de pontos (GeoSampa; ver `pesquisa/referencias_visuais.md`) e o código da parada (`cp`) para a API Olho Vivo (`pesquisa/olho_vivo.md`).
- **Estado:** não implementada no app. É proposta de uso dos dados, não funcionalidade existente.
