# Hexágonos e níveis de atenção

## O que é um hexágono (H3)
H3 é um sistema aberto de grade hexagonal. No Zonari, o hexágono de resolução 9 tem aresta de cerca de 170 m, menor que um bairro e maior que um endereço. Por isso o aviso fala de um trecho, não do bairro todo.

## Cores e níveis no protótipo
No protótipo, o mapa mostra hexágonos coloridos por nível de atenção: baixo, médio e alto, em verde, amarelo e laranja. Nunca vermelho forte, para não soar como alarme. Tocar num hexágono abre os detalhes: nível de atenção, relatos recentes, contagem de confirmações e o botão "Fazer um relato".

## Aviso escrito por IA
A IA lê os relatos e os agregados de BO do hexágono e escreve um aviso curto (até 280 caracteres) com nível baixo, moderado ou elevado, categorias e até 3 recomendações práticas. O tom é de atenção, sem alarmismo. O nível é limitado pelo volume: elevado só com muitos sinais (pelo menos 10 entre relatos e BOs dos últimos 30 dias e ao menos 3 relatos). No app, o resumo aparece no detalhe do hexágono quando você abre uma área no mapa: é gerado na hora, guardado por até 24 horas e refeito quando entra um relato novo na área. Só aparece se passar nas verificações; senão o app mostra que o resumo está indisponível. Os BOs entram como média mensal dos últimos 12 meses.

## Aviso aguardando revisão
Um aviso pode ficar "em moderação" quando os relatos têm dado pessoal, linguagem alarmista, tentativa de manipular a IA ou quando a IA não consegue gerar uma saída válida. Nesse caso ele não é publicado sozinho: uma pessoa revisa antes.
