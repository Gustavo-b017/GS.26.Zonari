# Erros comuns e como resolver

## endereco_nao_localizado
O endereço foi confirmado, mas não foi encontrado na tabela de logradouros: a rua não está na base, o CEP não bate com nenhum logradouro parecido, ou a cidade/UF não é São Paulo/SP. Digitar o endereço à mão não resolve se a rua não está na base. A base de ruas hoje cobre só 42 logradouros. Solução: use "Marcar no mapa" e arraste o pin até a casa. [PLANEJADO] geocodificador completo.

## endereco_invalido
O formato de algum campo está errado: CEP fora do padrão de 8 dígitos, UF inválida ou número do imóvel inválido. Corrija o campo indicado e confirme de novo.

## Foto recusada ou leitura ruim
Imagem acima de 10 MB é recusada (erro 413). Arquivo que não é imagem (JPG ou PNG) é recusado (erro 422). Foto borrada, cortada ou escura piora a leitura: refaça a foto com a conta inteira, bem iluminada e reta, ou digite o endereço, ou marque no mapa.

## Hexágono na fronteira
Um endereço muito perto da divisa entre dois hexágonos pode cair no vizinho, porque a localização é por rua, não por número. Se o hexágono parecer errado, corrija o endereço ou marque a casa no mapa.

## Meu relato não aparece no nível do hexágono
O relato só passa a contar depois da confirmação de outro morador. Peça a um vizinho que confirme. Ele aparece como pin no mapa, mas só muda a cor depois de confirmado. Depois de 30 dias o ponto expira.

## Meu relato foi recusado
A descrição passa de 140 caracteres, tem CPF, telefone, e-mail ou placa, ou o local está fora de São Paulo. Tire o dado pessoal e envie de novo. "Você já relatou isto aqui." significa que já existe seu relato ou sua confirmação do mesmo tipo a até 50 metros.

## E-mail ou senha incorretos e muitas tentativas
"E-mail ou senha incorretos." na entrada: confira os dados. Depois de várias tentativas erradas seguidas o app bloqueia por um tempo (erro 429): espere alguns minutos. Criar conta exige senha com pelo menos 8 caracteres e e-mail ainda não usado.

## Código de convite inválido ou expirado
O código do círculo vale 48 horas e só pode ser usado uma vez. "Código inválido ou expirado": peça um novo código a quem convidou. "Você já faz parte desse círculo ou este é o seu próprio código": o vínculo já existe ou você digitou o código que gerou.

## Assistente de dúvidas indisponível ou com limite
Se o assistente diz que está indisponível, tente de novo mais tarde. Há um limite de 20 perguntas a cada 15 minutos por pessoa (erro 429), e a pergunta tem até 500 caracteres.
