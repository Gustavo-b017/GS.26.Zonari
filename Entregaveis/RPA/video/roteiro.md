# Roteiro do vídeo (até 3 min)

Uma voz explicando a solução e o robô rodando; não precisa aparecer o rosto. Fala em 1ª pessoa, ritmo calmo (~140 palavras/min, cerca de 400 palavras no total).

| Tempo | Na tela | Fala |
|---|---|---|
| 0:00-0:20 | Slide ou README com o logo/nome Zonari e o mapa de hexágonos | "Oi, eu sou o Gustavo Bezerra Assumção, RM 553076, da turma 4ESPR. O Zonari é um app de segurança comunitária por bairro: mostra onde há mais registros de ocorrência, sempre com o tom de atenção, nunca de perigo. Parte dos dados vem de relatos de moradores, e é aqui que mora o gargalo." |
| 0:20-0:45 | `analise/bpm/as_is.png` em tela cheia | "Hoje um moderador voluntário recebe cerca de 80 relatos por dia. Ele copia, procura duplicados, apaga CPF e telefone, confere bairro, categoria e coordenada, e digita cada relato válido no Portal Zonari. São mais de cinco horas por dia, com erro humano e risco de LGPD." |
| 0:45-1:10 | Resultado do assessment (`relatorio/prints/assessment.png`) e a tabela RPA x API do relatório (seção 3) | "No assessment, o processo deu baixo esforço, 11%, e alto benefício, 83%, cerca de 0,67 de FTE. Avaliei também o download dos BOs da SSP-SP: ali existe acesso HTTP direto, então RPA seria pior que um script, e não automatizei. Já a triagem não tem API, por isso o RPA é a solução tática até o app ter backend próprio." |
| 1:10-1:25 | `analise/bpm/to_be.png` | "No To-Be, o robô lê a planilha, aplica as sete regras de triagem em ordem e registra só os relatos válidos no Portal Zonari, sem nunca digitar nome, CPF ou telefone. O que falha vira status de revisão ou duplicado, e o moderador só decide esses casos." |
| 1:25-2:20 | UiPath Studio: `Main.xaml` aberto (mostrar a árvore: Excel Process Scope > Use Excel File > For Each Excel Row > If / Else If > Use Browser com Type Into, Click, Get Text, Write Cell), clicar em Depurar > Executar; o Edge abre o Portal Zonari e o robô digita; mostrar a planilha com status e protocolo aparecendo | "Este é o projeto no UiPath Studio. Usei só os componentes vistos em aula: o robô abre a planilha, monta as listas de bairros e categorias e, para cada relato, passa por um If / Else If com as regras. Se for válido, abre o Edge, digita os seis campos no Portal Zonari, clica em Registrar, lê o protocolo e grava na planilha. Vou executar. Aqui o robô digitando, o protocolo ZN voltando para a coluna K e o status na coluna J. Revisão e duplicado só ganham o status, sem ir ao portal. Se o protocolo vier vazio, vira falha de envio e é refeito na próxima execução." |
| 2:20-2:40 | Message Box com o resumo; clicar em Exportar no portal e abrir o `relatos_aprovados.csv` baixado | "Terminou. O resumo mostra 38 relatos lidos, 18 aprovados, 17 em revisão e 3 duplicados, sem falhas, igual ao esperado. O robô clica em Exportar e o portal baixa o CSV de aprovados com o mesmo esquema que o pipeline de Dados do Zonari lê, então ele entra direto nos hexágonos H3 do mapa." |
| 2:40-3:00 | Seção 7 do relatório (tabela de ROI) e tela final com o nome | "No business case, o piloto com UiPath Community se paga em menos de dois meses; com licença comercial, em cerca de dez. É uma solução tática: o portal é nosso, e quando tiver backend próprio a validação passa para ele. Obrigado!" |

Se passar de 3:00, corte a fala do 0:45-1:10 ou do 2:40-3:00 antes de acelerar a voz.

## Checklist de gravação

- [ ] Gravador: OBS Studio (captura de tela) ou Clipchamp; microfone testado (gravar 10 s e ouvir). Sem rosto.
- [ ] Resolução 1920x1080, 30 fps, zoom do Studio em 125% para o texto ficar legível.
- [ ] Fechar notificações, e-mail, chat e abas pessoais; nada com dado real na tela.
- [ ] Abrir antes, em abas/janelas separadas: `as_is.png`, `to_be.png`, o print do assessment, o relatório (seções 3 e 7), o Studio com `Main.xaml`, o Portal Zonari (`robo/portal/index.html`) no Edge e a planilha `relatos_recebidos.xlsx` para mostrar status e protocolo.
- [ ] Rodar `python robo/referencia/gerar_dados.py` antes de gravar: limpa a planilha (o robô escreve nela; sem reset ele pula tudo). Fechar `Data/Input/relatos_recebidos.xlsx` no Excel.
- [ ] Limpar a base do portal: abrir `robo/portal/index.html` no Edge e clicar em **Limpar base** (senão o protocolo não recomeça em `ZN-0001`).
- [ ] No Edge, em `edge://extensions`, permitir na extensão UiPath o acesso a URLs de arquivo (o portal abre como `file:///`).
- [ ] Ensaiar uma vez cronometrando; a execução abre o Edge e digita 18 relatos; deixe Studio, Edge e planilha visíveis (ou corte a espera na edição).
- [ ] Gravar, exportar em MP4 com no máximo 3:00 e subir (YouTube não listado, Drive ou OneDrive com link aberto para quem tem o link). Testar o link em janela anônima.
- [ ] Salvar o link em `Entregaveis/RPA/video/link.txt` (só a URL, uma linha) e rodar `python relatorio/gerar.py` de novo.
