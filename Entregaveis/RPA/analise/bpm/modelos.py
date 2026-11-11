"""Modelos BPMN (As-Is e To-Be) da triagem de relatos. Fonte única para .bpmn e .png.

Nó: (id, tipo, rótulo, lane, coluna, linha) -- tipo: start|end|task|xor|and|timer.
Linha = deslocamento vertical na lane (px, 0 = centro). Boundary: (id, 'errb', rótulo, tarefa_alvo).
Aresta: (origem, destino, rótulo, saída, entrada[, lift]) -- lados: r|l|t|b.
"""

AS_IS = dict(
    nome="Zonari: Triagem manual de relatos de moradores (As-Is)",
    arquivo="as_is", processo="Process_AsIs", pool="Pool_AsIs",
    lanes=[("Morador", 100), ("Moderador", 190), ("Planilha / Portal Zonari", 120)],
    nos=[
        ("start", "start", "Morador quer relatar ocorrência", 0, 0, 0),
        ("form", "task", "Preencher formulário de relato", 0, 1, 0),
        ("reg", "task", "Registrar relato na planilha de respostas", 2, 2, 0),
        ("copy", "task", "Copiar relato para a planilha de trabalho", 1, 3, -35),
        ("dup", "task", "Procurar relato duplicado", 1, 4, -35),
        ("g1", "xor", "Relato duplicado?", 1, 5, -35),
        ("soma", "task", "Somar confirmação ao relato existente", 2, 6, 0),
        ("end1", "end", "Confirmação registrada", 2, 7, 0),
        ("pii", "task", "Apagar dados pessoais do texto", 1, 6, -35),
        ("chk", "task", "Conferir bairro e categoria", 1, 7, -35),
        ("coord", "task", "Checar coordenada no mapa", 1, 8, -35),
        ("g2", "xor", "Relato válido e seguro?", 1, 9, -35),
        ("hold", "task", "Segurar relato e anotar o motivo", 1, 10, 45),
        ("end2", "end", "Relato retido", 1, 11, 45),
        ("dig", "task", "Digitar relato no Portal Zonari", 2, 10, 0),
        ("send", "task", "Exportar relatos do portal para o pipeline", 2, 11, 0),
        ("end3", "end", "Relato publicado", 2, 12, 0),
    ],
    arestas=[
        ("start", "form", "", "r", "l"), ("form", "reg", "", "r", "t"),
        ("reg", "copy", "", "r", "b"), ("copy", "dup", "", "r", "l"),
        ("dup", "g1", "", "r", "l"), ("g1", "soma", "sim", "b", "l"),
        ("g1", "pii", "não", "r", "l"), ("soma", "end1", "", "r", "l"),
        ("pii", "chk", "", "r", "l"), ("chk", "coord", "", "r", "l"),
        ("coord", "g2", "", "r", "l"), ("g2", "dig", "sim", "b", "l"),
        ("g2", "hold", "não", "r", "l"), ("hold", "end2", "", "r", "l"),
        ("dig", "send", "", "r", "l"), ("send", "end3", "", "r", "l"),
    ],
)

TO_BE = dict(
    nome="Zonari: Triagem automatizada de relatos com robô UiPath (To-Be)",
    arquivo="to_be", processo="Process_ToBe", pool="Pool_ToBe",
    lanes=[("Morador", 90), ("Robô UiPath", 260), ("Portal Zonari (MVP)", 100),
           ("Moderador (exceções)", 170)],
    nos=[
        ("start", "start", "Morador quer relatar ocorrência", 0, 0, 0),
        ("form", "task", "Preencher formulário de relato", 0, 1, 0),
        ("cfg", "task", "Abrir planilha e montar listas de bairros e categorias", 1, 2, 0),
        ("prox", "task", "Ler próximo relato sem status", 1, 3, 0),
        ("val", "task", "Aplicar as 7 regras de triagem em ordem", 1, 4, 0),
        ("g1", "xor", "Passou nas 7 regras?", 1, 5, 0),
        ("dig", "task", "Digitar 6 campos no portal e clicar Registrar", 1, 6, 0),
        ("port", "task", "Registrar relato e exibir protocolo ZN-NNNN", 2, 7, 0),
        ("grav", "task", "Ler protocolo e gravar status (APROVADO ou FALHA)", 1, 7, 0),
        ("rej", "task", "Gravar status REVISAO ou DUPLICADO na planilha", 1, 6, 85),
        ("g2", "xor", "Há mais relatos?", 1, 8, 0),
        ("exp", "task", "Clicar Exportar no portal", 1, 9, 0),
        ("csv", "task", "Baixar CSV dos aprovados", 2, 9, 0),
        ("msg", "task", "Exibir resumo na Message Box", 1, 10, 0),
        ("mrev", "task", "Revisar relatos com status REVISAO ou DUPLICADO", 3, 10, 0),
        ("g3", "xor", "Pode publicar?", 3, 11, 0),
        ("end_lib", "end", "Relato registrado manualmente no portal", 3, 12, -40),
        ("end_desc", "end", "Relato descartado", 3, 12, 40),
    ],
    arestas=[
        ("start", "form", "", "r", "l"), ("form", "cfg", "", "r", "t"),
        ("cfg", "prox", "", "r", "l"), ("prox", "val", "", "r", "l"),
        ("val", "g1", "", "r", "l"), ("g1", "dig", "sim", "r", "l"),
        ("g1", "rej", "não", "b", "l"), ("dig", "port", "", "r", "l"),
        ("port", "grav", "", "t", "b"), ("grav", "g2", "", "r", "l"),
        ("rej", "g2", "", "r", "b"), ("g2", "prox", "sim", "t", "t", 90),
        ("g2", "exp", "não", "r", "l"), ("exp", "csv", "", "b", "t"),
        ("csv", "msg", "", "r", "l"), ("msg", "mrev", "", "b", "t"),
        ("mrev", "g3", "", "r", "l"), ("g3", "end_lib", "sim", "r", "l"),
        ("g3", "end_desc", "não", "b", "l"),
    ],
)
