# Indicadores de impacto

Baseline só quando computável a partir de dados reais do repositório; senão "a medir". Metas são hipóteses do autor, a recalibrar depois da validação. O app está no ar desde 11/11/2026 e ainda não tem uso real de moradores: indicadores de uso são "a medir".

| Indicador | Fórmula | Fonte do dado | Baseline | Meta (hipótese) | ODS |
|---|---|---|---|---|---|
| Hexágonos com cobertura de dado oficial | Linhas de `gold.atencao_hexagono` | Pipeline de Dados (`Entregaveis/Dados/evidencias/consulta_camadas.txt`) | 10.100 hexágonos H3 res 9 (execução real) | Manter cobertura da capital de SP | 11.7 |
| Hexágonos ativos | Hexágonos com 1 ou mais relatos confirmados nos últimos 30 dias | Tabelas `pontos` e `confirmacoes` do app | A medir | A definir após o piloto | 11.7 |
| Relatos confirmados por semana | Pontos com 1 ou mais confirmações de outro morador, criados na semana | `pontos` e `confirmacoes` | A medir | A definir após o piloto | 9, 11.7 |
| Tempo médio de confirmação | Média de (1ª confirmação de outro morador - `criado_em` do ponto) | `pontos` e `confirmacoes` (`criado_em`) | A medir | Menor que 48 h (hipótese) | 11.7 |
| Taxa de confirmação | Relatos confirmados / relatos criados | `pontos` e `confirmacoes` | A medir | A definir após o piloto | 11.7 |
| Moradores com casa cadastrada | Usuários com casa / usuários cadastrados | `casas` e `usuarios` | A medir | A definir após o piloto | 11.7 |
| Círculos ativos | Moradores com 1 ou mais membros no círculo | `membros_circulo` | A medir | A definir após o piloto | 11.7 |
| Hexágonos em nível elevado (contexto) | Hexágonos `elevado` no trimestre / total de hexágonos | `gold.atencao_trimestral_hexagono` | 2026-T3: 951 de 10.100 (9,4%); 2025-T4: 961 | Acompanhar; o Zonari informa, não afirma reduzir ocorrência | 11.7 |
| Contratos institucionais ativos | Contratos assinados com prefeitura, guarda, condomínio ou empresa | Controle comercial (não existe sistema) | 0 | 1 piloto (hipótese) | 11, 9 |

## Como contribui aos ODS

- **ODS 11, meta 11.7** (espaços públicos seguros e inclusivos): o mapa mostra atenção por hexágono de ~170 m, sem rotular o bairro inteiro.
- **ODS 9** (infraestrutura urbana): relatos de luz apagada e calçada ruim ficam no mapa como pontos de atenção depois de confirmados por outro morador.
- Limites do MVP: os relatos não são encaminhados a órgão de zeladoria; os BOs entram pelo pipeline com a base real da SSP (carga mensal), não ao vivo.

Os 10.100 hexágonos são da camada gold completa; o app carrega a semente de 12 meses (9.297 hexágonos com atenção maior que zero, em `app/backend/seed/hexagonos.csv`).
