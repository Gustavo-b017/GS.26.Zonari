# Erros comuns e como resolver

## endereco_nao_localizado
O endereço foi confirmado, mas não foi encontrado na tabela de logradouros: a rua não está na base, o CEP não bate com nenhum logradouro parecido, ou a cidade/UF não é São Paulo/SP. Digitar o endereço à mão não resolve se a rua não está na base. A tabela atual cobre só 42 logradouros; [PLANEJADO] geocodificador completo para produção.

## endereco_invalido
O formato de algum campo está errado: CEP fora do padrão de 8 dígitos, UF inválida ou número do imóvel inválido. Corrija o campo indicado e confirme de novo.

## Foto recusada ou leitura ruim
Imagem acima de 10 MB é recusada (erro 413). Arquivo que não é imagem (JPG ou PNG) é recusado (erro 422). Foto borrada, cortada ou escura piora a leitura: refaça a foto com a conta inteira, bem iluminada e reta.

## Hexágono na fronteira
Um endereço muito perto da divisa entre dois hexágonos pode cair no vizinho, porque a localização é por rua, não por número. Se o hexágono parecer errado, corrija o endereço.

## Relato não aparece no nível do hexágono
O relato só passa a contar depois da confirmação de outro morador. Peça a um vizinho que confirme.
