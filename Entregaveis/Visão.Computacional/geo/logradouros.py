"""Tabela curada de logradouros reais de São Paulo (endereço público de rua, sem pessoa).

CEP e lat/lng são aproximados em nível de logradouro (centro do trecho) — suficientes
para os testes sintéticos e para o hexágono H3 res. 9 (~170 m de aresta), não para
geocodificação de número de porta. Usada pelo gerador (sintetico/) e pelo geocodificador.
Campos: (logradouro, bairro, cep, lat, lng)
"""

LOGRADOUROS = [
    ("Avenida Paulista", "Bela Vista", "01310-100", -23.5614, -46.6559),
    ("Rua Augusta", "Consolação", "01305-000", -23.5538, -46.6508),
    ("Rua da Consolação", "Consolação", "01302-000", -23.5530, -46.6559),
    ("Rua Oscar Freire", "Jardim Paulista", "01426-001", -23.5619, -46.6700),
    ("Rua Haddock Lobo", "Cerqueira César", "01414-001", -23.5580, -46.6620),
    ("Rua Vergueiro", "Liberdade", "01504-001", -23.5710, -46.6350),
    ("Avenida da Liberdade", "Liberdade", "01502-001", -23.5580, -46.6355),
    ("Rua Teodoro Sampaio", "Pinheiros", "05406-000", -23.5640, -46.6770),
    ("Rua dos Pinheiros", "Pinheiros", "05422-001", -23.5660, -46.6830),
    ("Avenida Brigadeiro Faria Lima", "Itaim Bibi", "01452-000", -23.5780, -46.6860),
    ("Rua Joaquim Floriano", "Itaim Bibi", "04534-002", -23.5840, -46.6750),
    ("Rua Pamplona", "Jardim Paulista", "01405-001", -23.5660, -46.6600),
    ("Alameda Santos", "Cerqueira César", "01419-002", -23.5640, -46.6490),
    ("Rua Domingos de Morais", "Vila Mariana", "04009-002", -23.5880, -46.6370),
    ("Avenida Ipiranga", "República", "01046-010", -23.5440, -46.6430),
    ("Rua Bela Cintra", "Consolação", "01415-000", -23.5600, -46.6590),
    ("Rua Frei Caneca", "Consolação", "01307-001", -23.5540, -46.6530),
    ("Rua Cardeal Arcoverde", "Pinheiros", "05408-001", -23.5640, -46.6800),
    ("Rua Fidalga", "Vila Madalena", "05432-070", -23.5560, -46.6920),
    ("Rua Harmonia", "Vila Madalena", "05435-000", -23.5530, -46.6900),
    ("Rua Aspicuelta", "Vila Madalena", "05433-010", -23.5570, -46.6910),
    ("Avenida Rebouças", "Pinheiros", "05401-300", -23.5670, -46.6710),
    ("Avenida Lins de Vasconcelos", "Cambuci", "01538-001", -23.5720, -46.6240),
    ("Rua Tutoia", "Paraíso", "04007-000", -23.5750, -46.6420),
    ("Avenida Jabaquara", "Mirandópolis", "04045-002", -23.6070, -46.6420),
    ("Avenida Santo Amaro", "Vila Nova Conceição", "04506-000", -23.5960, -46.6700),
    ("Avenida Ibirapuera", "Moema", "04029-000", -23.6070, -46.6650),
    ("Alameda Jauaperi", "Moema", "04523-013", -23.6000, -46.6640),
    ("Avenida Angélica", "Higienópolis", "01228-200", -23.5430, -46.6550),
    ("Rua Maranhão", "Higienópolis", "01240-001", -23.5420, -46.6600),
    ("Rua Tabapuã", "Itaim Bibi", "04533-001", -23.5800, -46.6740),
    ("Avenida Cruzeiro do Sul", "Canindé", "02031-000", -23.5170, -46.6290),
    ("Avenida Tiradentes", "Luz", "01101-010", -23.5310, -46.6340),
    ("Rua Voluntários da Pátria", "Santana", "02011-000", -23.5000, -46.6290),
    ("Avenida Casper Líbero", "Santa Ifigênia", "01033-000", -23.5390, -46.6350),
    ("Rua da Mooca", "Mooca", "03103-001", -23.5580, -46.5990),
    ("Avenida Paes de Barros", "Mooca", "03114-000", -23.5590, -46.5900),
    ("Rua Cotoxó", "Pompeia", "05021-000", -23.5290, -46.6820),
    ("Rua Clélia", "Lapa", "05042-000", -23.5230, -46.7020),
    ("Avenida Nove de Julho", "Bela Vista", "01313-000", -23.5650, -46.6480),
    ("Rua Loefgren", "Vila Clementino", "04040-030", -23.5970, -46.6470),
    ("Rua Pedro de Toledo", "Vila Clementino", "04039-002", -23.5980, -46.6500),
]
