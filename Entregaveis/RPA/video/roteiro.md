# Roteiro do vídeo (até 3 min)

Uma voz explicando a solução e o robô rodando; não precisa aparecer o rosto. Fala em 1ª pessoa, ritmo calmo (~140 palavras/min, cerca de 400 palavras no total).

| Tempo | Na tela | Fala |
|---|---|---|
| 0:00-0:20 | Slide ou README com o logo/nome Zonari e o mapa de hexágonos | "Oi, eu sou o Gustavo Bezerra Assumção, RM 553076, da turma 4ESPR. O Zonari é um app de segurança comunitária por bairro: mostra onde há mais registros de ocorrência, sempre com o tom de atenção, nunca de perigo. Parte dos dados vem de relatos de moradores, e é aqui que mora o gargalo." |
| 0:20-0:45 | `analise/bpm/as_is.png` em tela cheia | "Hoje um moderador voluntário recebe cerca de 80 relatos por dia. Ele copia, procura duplicados, apaga CPF e telefone, confere bairro, categoria e coordenada, e digita tudo na planilha. São mais de cinco horas por dia, com erro humano e risco de LGPD." |
| 0:45-1:10 | Resultado do assessment (`relatorio/prints/assessment.png`) e a tabela RPA x API do relatório (seção 3) | "No assessment, o processo deu baixo esforço, 11%, e alto benefício, 83%, cerca de 0,67 de FTE. Avaliei também o download dos BOs da SSP-SP: ali existe acesso HTTP direto, então RPA seria pior que um script, e não automatizei. Já a triagem não tem API, por isso o RPA é a solução tática até o app ter backend próprio." |
| 1:10-1:25 | `analise/bpm/to_be.png` | "No To-Be, o robô lê a planilha, mascara dados pessoais, valida cada relato, agrupa duplicados e separa o que precisa de revisão humana. O moderador só decide os casos ambíguos." |
| 1:25-2:20 | UiPath Studio: `Main.xaml` aberto (mostrar rápido os workflows no painel Projeto), clicar em Depurar > Executar; painel Saída com os logs correndo | "Este é o projeto no UiPath Studio. O Main chama Inicializar, LerRelatos, e para cada linha TriarRelato e RegistrarRelato; depois GravarSaidas e GerarResumo. A leitura tem Retry Scope, cada linha tem seu Try Catch, e há um Try Catch global. Vou executar. Aqui nos logs aparecem os relatos sendo lidos, os aprovados em Info e os enviados à revisão em Warn. A linha com carimbo ilegível gera um Error, vai para revisão, e o robô continua." |
| 2:20-2:40 | Pasta `Data/Output` no explorador: abrir `resumo_execucao.txt`, depois `relatos_aprovados.csv` | "Terminou. O resumo mostra 38 relatos lidos, 20 aprovados, 3 duplicados agrupados com 23 confirmações e 15 na fila de revisão, igual ao esperado. O CSV de aprovados tem o mesmo esquema que o pipeline de Dados do Zonari lê, então ele entra direto nos hexágonos H3 do mapa." |
| 2:40-3:00 | Seção 7 do relatório (tabela de ROI) e tela final com o nome | "No business case, o piloto com UiPath Community se paga em menos de dois meses; com licença comercial, em cerca de dez. É uma solução tática, e quando o app tiver backend próprio a validação passa para ele. Obrigado!" |

Se passar de 3:00, corte a fala do 0:45-1:10 ou do 2:40-3:00 antes de acelerar a voz.

## Checklist de gravação

- [ ] Gravador: OBS Studio (captura de tela) ou Clipchamp; microfone testado (gravar 10 s e ouvir). Sem rosto.
- [ ] Resolução 1920x1080, 30 fps, zoom do Studio em 125% para o texto ficar legível.
- [ ] Fechar notificações, e-mail, chat e abas pessoais; nada com dado real na tela.
- [ ] Abrir antes, em abas/janelas separadas: `as_is.png`, `to_be.png`, o print do assessment, o relatório (seções 3 e 7), o Studio com `Main.xaml`, o explorador em `robo/Data/Output`.
- [ ] Limpar `robo/Data/Output/` (apagar os arquivos, manter `.gitkeep`) para mostrar as saídas nascendo na execução. Fechar `Data/Input/relatos_recebidos.xlsx` no Excel.
- [ ] Ensaiar uma vez cronometrando; a execução do robô leva poucos segundos, deixe o painel Saída visível.
- [ ] Gravar, exportar em MP4 com no máximo 3:00 e subir (YouTube não listado, Drive ou OneDrive com link aberto para quem tem o link). Testar o link em janela anônima.
- [ ] Salvar o link em `Entregaveis/RPA/video/link.txt` (só a URL, uma linha) e rodar `python relatorio/gerar.py` de novo.
