# Visão geral do Zonari

Status: o que existe hoje são o protótipo clicável (PoC com dados fictícios) e, separado dele, o componente de OCR de cadastro e a IA de avisos/ajuda desta entrega, que também está ligada ao app (resumo no detalhe do hexágono e botão de dúvidas para quem está logado). O app final em produção ainda não existe: tudo marcado [PLANEJADO] é intenção do produto, não funcionalidade pronta.

## O que é o Zonari
O Zonari é um app de segurança comunitária por bairro. A cidade é dividida em hexágonos (grade H3) e o morador vê o nível de atenção do espaço onde mora e circula (um hexágono e seus pontos de atenção), não do bairro inteiro. O slogan é "Zonari: cuidar de quem é seu". A comunicação usa a palavra "atenção", nunca "perigo" ou "zona de risco", para não estigmatizar bairros.

## De onde vêm os dados
Cada hexágono combina três camadas: (1) oficial, com boletins de ocorrência da SSP-SP; (2) colaborativa, com relatos dos moradores (poste apagado, rua deserta, ponto de referência); (3) contexto, como o horário do dia. [PLANEJADO] A integração automática com os dados da SSP-SP depende do pipeline de dados e ainda não está ligada ao app. Boletim de ocorrência não equivale a crime ocorrido: há subnotificação, e isso é considerado nos avisos.

## Para quem é
Morador (uso diário), prefeitura e guarda municipal (painel de hexágonos como sinal) e condomínios/empresas (planos em grupo). [PLANEJADO] Os planos pagos e o painel institucional não existem no protótipo.
