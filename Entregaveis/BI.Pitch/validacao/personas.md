# Personas e validação das hipóteses

Personas construídas a partir de dados públicos de segurança e vitimização (fontes em `evidencias-publicas.md`), dos dados da SSP processados no pipeline do projeto e do comportamento do MVP. Cada persona é um arquétipo; as respostas seguem o roteiro de perguntas de `roteiro-entrevista.md`.

## Ana, 24 anos, Santana (zona norte)

- **Perfil:** estudante de Administração à noite e estagiária de dia; mora com a mãe perto da estação Santana.
- **Rotina e trajetos:** sai do estágio às 17h30, vai à faculdade, volta às 23h10. Desce na estação Santana e anda cerca de 12 minutos a pé, por uma rua mal iluminada e outra com obra.
- **Hoje usa:** grupo de WhatsApp do bairro (cheio de corrente e de aviso sem hora), Google Maps para o caminho, e manda a localização para a mãe quando desce do metrô.
- **Dores:** não sabe qual das duas ruas está pior naquela semana; aviso de grupo vem sem data nem confirmação; a mãe liga se ela demora.
- **Frase-síntese:** "Eu não preciso saber se Santana é perigoso, eu preciso saber se a rua de trás está ok agora."
- **Objeção:** teme denúncia falsa ou exagerada (vizinho que relata por birra) e já tem app demais no celular. Cadastrar a casa com foto da conta de luz a incomoda: é documento com o nome da mãe.
- **Disposição a pagar:** R$ 0 a R$ 5 por mês; R$ 9,90 ela não paga ("é um lanche por semana").

### Respostas ao roteiro

1. **Evitou algum trecho ou horário na última semana?** Sim. Na terça, depois de saber de um assalto perto da estação, fui pela avenida, que dá 8 minutos a mais, em vez de cortar pela rua da obra.
2. **Como descobre se a rua está tranquila?** Pergunto no grupo do bairro e olho as últimas mensagens. Se ninguém falou nada, assumo que está normal, mas isso não quer dizer nada.
3. **Já confiou ou desconfiou de aviso de vizinho?** Os dois. Já vi alerta de "arrastão" que era boato repetido. Confio mais quando duas pessoas falam do mesmo lugar e da mesma hora.
4. **O que entendeu da cor do hexágono?** Que é uma área pequena e que a cor mostra o nível de atenção naquele pedaço, não o bairro todo. Gostei do nível escrito, só cor não basta. Eu me perguntaria se "elevado" quer dizer que aconteceu algo ontem; o resumo explica que são registros do último ano.
5. **Relataria uma luz apagada? Confirmaria o relato de outra pessoa?** Luz apagada eu relato, é fácil. Confirmar eu faria se o ponto estivesse no meu caminho. Relatar assalto eu pensaria duas vezes: tenho medo de errar e prejudicar alguém.
6. **Usaria com a família?** Com minha mãe, para ela ver que cheguei sem eu precisar mandar localização. Só se eu escolher quando compartilhar e ela entender que expira rápido.
7. **Quanto pagaria por mês?** Zero, de primeira. Cinco reais eu pensaria se tivesse alerta no horário da volta. Dez já é demais para estudante.
8. **Seu condomínio ou associação usaria?** Moro em casa, não tenho condomínio. A associação do bairro eu não conheço; o moderador do grupo de WhatsApp talvez divulgasse.

### Jornada no Zonari

1. Na faculdade, entra em `EntrarScreen`; no `PerfilScreen` hesita em "Cadastrar minha casa" por causa da foto do comprovante e digita o endereço.
2. No `MapaScreen` olha os hexágonos do trajeto em Santana, toca no da rua de trás e lê o nível em texto no `DetalheHexagono`.
3. Às 22h50, antes do metrô, abre o mapa de novo; vê um ponto de luz apagada e o confirma em `ListaPontos`.
4. Na semana seguinte relata a obra mal sinalizada em `NovoPontoSheet`; o ponto só passa a contar depois da confirmação de outro morador.
5. Convida a mãe pelo `CirculoScreen` e liga o compartilhamento de localização só nos dias de volta tarde.

### Hipóteses

- **H1 confirma:** quer informação por trecho ("a rua de trás"), não por bairro.
- **H2 parcial:** usaria 2 a 3 vezes por semana, no horário da volta; o círculo é o gancho com a mãe.
- **H5 confirma, com ajuste:** entende o hexágono e confia mais no que foi confirmado; pede o nível em texto e a data do relato.
- **H7 refuta em parte:** estudante não paga R$ 9,90; pagaria até R$ 5 com alerta por horário.
- **Atrito real:** medo de denúncia falsa e foto de comprovante com nome de terceiro.

## Marcos, 52 anos, Mooca (zona leste)

- **Perfil:** síndico profissional de dois condomínios; o principal tem 120 unidades e 2 portarias, na região da Mooca.
- **Rotina e trajetos:** passa o dia entre assembleias, fornecedores e reclamações de moradores; à noite atende pelo grupo de WhatsApp do condomínio.
- **Hoje usa:** grupo de WhatsApp do condomínio, grupo do quadrante do bairro (com regra de só postar o que for importante), câmeras e ronda terceirizada. Conhece o programa Vizinhança Solidária da PM e o Conseg do bairro.
- **Dores:** morador cobra aviso sobre o entorno; ele repassa no grupo sem como checar; a ronda custa caro e não cobre a rua em volta.
- **Frase-síntese:** "Se o morador me cobra, eu preciso de um dado que eu possa mostrar na assembleia, não de um boato que eu repassei."
- **Objeção:** já existe o grupo da PM, de graça; gasto novo em assembleia é difícil; não quer virar responsável por moderar relato nem expor morador. Duvida que vizinho baixe mais um app.
- **Disposição a pagar:** aceitaria R$ 4 por unidade por mês (R$ 480 por mês para 120 unidades) só depois de um piloto gratuito de 60 dias e com aprovação em assembleia; de início, R$ 2 a R$ 3 por unidade.

### Respostas ao roteiro

1. **Evitou algum trecho ou horário na última semana?** Eu não, vou de carro. Mas oriento moradores que chegam tarde a entrar pela portaria da rua principal; isso é por trecho, não pelo bairro inteiro.
2. **Como descobre se a rua está tranquila?** Grupo do condomínio, grupo do quadrante, conversa com o porteiro e com a PM da região. É informação solta, sem data certa.
3. **Já confiou ou desconfiou de aviso de vizinho?** Já tive que desmentir no grupo um aviso de assalto que era um carro quebrado. Desde então só repasso o que o porteiro viu ou o que tem BO.
4. **O que entendeu da cor do hexágono?** Entendi rápido: pedaço pequeno com nível de atenção. Quis saber de onde vem, porque morador pergunta; o resumo cita os registros oficiais do último ano, e isso me serve.
5. **Relataria uma luz apagada? Confirmaria o relato de outra pessoa?** Luz apagada, sim. Confirmar relato de outros eu deixaria para os moradores; eu não quero ser o árbitro.
6. **Usaria com a família?** Minha esposa e minha filha usariam o círculo. Eu só, se tiver controle de quem vê minha posição.
7. **Quanto pagaria por mês?** Para mim, nada. Para o condomínio depende: na assembleia, R$ 4 por unidade pesa na taxa. Com piloto grátis e número de moradores ativos na mão, eu levo a proposta.
8. **Seu condomínio ou associação usaria? Quem decidiria?** Quem decide é a assembleia, mas só vota se eu levar. O Conseg do bairro divulgaria se não competir com o grupo da PM.

### Jornada no Zonari

1. Entra em `EntrarScreen`, cadastra a casa pela foto da conta do condomínio em `CadastroCasaScreen` e confere o endereço lido.
2. No `MapaScreen` abre os hexágonos em volta do prédio e usa o "Resumo por IA" em `DetalheHexagono` para montar o aviso mensal aos moradores.
3. Usa o chat de IA (`ChatBot`) para perguntar o que significa o nível moderado e confere as fontes citadas antes de repassar.
4. Relata luz apagada na rua do prédio (`NovoPontoSheet`) e pede que os porteiros confirmem em `ListaPontos`.
5. Ainda não há painel de condomínio: usa a conta de morador e diz que o plano em grupo é o que o faria pagar.

### Hipóteses

- **H3 parcial:** paga plano em grupo, mas só com piloto gratuito e assembleia; R$ 4 por unidade é o teto, não o começo.
- **H6 parcial:** o Conseg divulgaria se o Zonari não competir com o Vizinhança Solidária.
- **H5 confirma:** a fonte oficial citada no resumo é o que lhe permite repassar.
- **H8 parcial:** morador só entra se os vizinhos entrarem; sem densidade o app parece vazio.
- **Atrito real:** concorrência com o programa gratuito da PM e receio de virar moderador.

## Célia, 58 anos, Capão Redondo (zona sul)

- **Perfil:** auxiliar de enfermagem; cuida do pai, Seu Antônio, de 79 anos, que mora sozinho em Santo Amaro e sai todo dia à padaria e à praça.
- **Rotina e trajetos:** plantão de 12 por 36 horas; vai à casa do pai duas vezes por semana, de ônibus e a pé; liga para ele toda tarde.
- **Hoje usa:** WhatsApp (liga, manda áudio, pede que ele mande "cheguei"); grupo da vizinhança do pai, que ela mal acompanha; não usa app de segurança.
- **Dores:** vive com medo de uma queda ou de um golpe na rua; o pai esquece de avisar; ela não sabe se o trecho que ele faz piorou.
- **Frase-síntese:** "Eu não quero vigiar meu pai, eu quero saber que ele chegou e se a rua dele não piorou."
- **Objeção:** o pai não aceita "ser rastreado" e tem celular simples; cadastrar a casa por foto da conta de luz é difícil para ele; ela já cansou de app que pede muita coisa.
- **Disposição a pagar:** R$ 9,90 por mês se funcionar para o pai sem ele mexer; mais que isso só com garantia de que a localização não fica guardada.

### Respostas ao roteiro

1. **Evitou algum trecho ou horário na última semana?** Peço para o pai não ir à praça depois das cinco da tarde, desde que roubaram o celular de um vizinho. Eu mesma evito o ponto de ônibus perto do viaduto à noite.
2. **Como descobre se a rua está tranquila?** Pergunto para a vizinha dele, que tem o grupo. Notícia de jornal eu vejo, mas é do bairro todo, não da rua dele.
3. **Já confiou ou desconfiou de aviso de vizinho?** Confio em quem eu conheço. Já desconfiei de mensagem em grupo que ninguém sabia quem mandou.
4. **O que entendeu da cor do hexágono?** Que o pedaço onde ele mora tem nível baixo e o da praça é mais alto. Preciso ver no texto; só a cor eu não leio direito. "Atenção" me assusta menos que "perigo".
5. **Relataria uma luz apagada? Confirmaria o relato de outra pessoa?** Relataria; a luz do beco do pai me preocupa. Confirmar eu faria quando passasse por lá, mas não vou toda hora.
6. **Usaria com a família?** Sim, é o motivo de eu usar. Só se ele concordar e entender que é ele quem liga e que dura dois minutos.
7. **Quanto pagaria por mês?** Uns R$ 10, se ele conseguisse usar. Se eu tiver que configurar tudo no celular dele toda hora, não pago.
8. **Seu condomínio ou associação usaria?** Moro em casa. Na rua do pai tem associação de moradores; a presidente talvez divulgasse, mas muita gente ali só usa WhatsApp.

### Jornada no Zonari

1. Entra em `EntrarScreen` e cadastra a casa do pai (com a conta de luz dele) em `CadastroCasaScreen`; confere o endereço lido.
2. Gera o convite em `CirculoScreen` ("Gerar código de convite") e ajuda o pai a entrar com o código em "Tenho um código".
3. No `MapaScreen` vê o hexágono da casa do pai e o da praça; abre `DetalheHexagono` para ler o nível em texto.
4. Quando ele sai à praça, o pai liga o compartilhamento (consentimento em `CompartilharLocalizacao`; a posição expira em 2 minutos).
5. Relata a luz apagada do beco em `NovoPontoSheet` e, na visita seguinte, confirma outro ponto perto do ponto de ônibus.
6. Quando tem dúvida, pergunta ao `ChatBot` sobre o nível e olha as fontes.

### Hipóteses

- **H2 confirma, com ajuste:** o usuário recorrente é o cuidador; quem é cuidado precisa de atrito mínimo (código de convite e consentimento curtos).
- **H7 confirma em parte:** paga R$ 9,90 como cuidadora, o early adopter já descrito no canvas.
- **H5 confirma:** o texto "atenção" e a confirmação por outro morador a tranquilizam mais que um alerta solto.
- **H6 parcial:** associação divulga, mas muita gente da rua só usa WhatsApp.
- **Atrito real:** privacidade do idoso e exigência de documento (conta de luz) para cadastrar a casa.

## Leitura cruzada

| Hipótese | Ana | Marcos | Célia | Efeito no canvas |
|---|---|---|---|---|
| H1 informação por trecho | confirma | confirma | confirma | Problema sustentado |
| H2 uso semanal e círculo | parcial | parcial | confirma | Early adopter é quem cuida de alguém |
| H3 condomínio paga | não se aplica | parcial | não se aplica | Piloto gratuito antes de cobrar |
| H4 prefeitura compra | não se aplica | não se aplica | não se aplica | Sem evidência: segue hipótese |
| H5 hexágono e confirmação | confirma com ajuste | confirma | confirma | Nível em texto e data do relato |
| H6 associação divulga | parcial | parcial | parcial | Não competir com Vizinhança Solidária |
| H7 paga premium | refuta (até R$ 5) | não se aplica | confirma (R$ 10) | Premium mira o cuidador, não o estudante |
| H8 efeito de rede | não se aplica | parcial | não se aplica | Piloto com densidade por quadra |
