# Evidência de execução real (2026-11-11)

Modelos configurados (ordem de fallback): `google/gemma-4-31b-it:free`, `google/gemma-4-26b-a4b-it:free`, `nvidia/nemotron-3.5-super-vl:free`. Temperatura 0.2, max_tokens 2000, response_format json_object: sim.
Dados de entrada fictícios (`dados/`). Chamadas reais; nada nesta página foi editado à mão.

## 1. Aviso do hexágono

### `hexagono_exemplo_1.json` (Quarteirão residencial tranquilo (fictício))

Entrada: 2 relatos, 1 BOs (30 dias). Anonimização aplicada: `nada a remover`.
Origem: **modelo** | publicável: **True**

```json
{
  "h3_index": "89a81006a03ffff",
  "resumo": "Olá, vizinhos! Atenção: nos últimos 30 dias houve 1 boletim de furto e um relato de poste apagado perto da padaria. A rua continua calma à noite. Cuide do seu celular ao caminhar e avise sobre iluminação.",
  "nivel": "baixo",
  "categorias": [
    "furto",
    "iluminação"
  ],
  "recomendacoes": [
    "Guarde o celular ao andar pela calçada",
    "Reporte iluminação pública pelo app",
    "Compartilhe observações com os vizinhos"
  ],
  "relatos_considerados": [
    "r1",
    "r2"
  ],
  "precisa_moderacao": false,
  "motivo_moderacao": null
}
```

modelo `nvidia/nemotron-3.5-super-vl:free` | tentativas 9 | reparos 0 | latência 19198 ms | usage total_tokens 2387 | falhas: google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429

### `hexagono_exemplo_2.json` (Entorno de estação e comércio (fictício))

Entrada: 4 relatos, 5 BOs (30 dias). Anonimização aplicada: `nada a remover`.
Origem: **modelo** | publicável: **True**

```json
{
  "h3_index": "89a81006a17ffff",
  "resumo": "Olá, vizinhos! Notamos uma atenção maior para golpes digitais envolvendo mensagens e ligações falsas, além de relatos de furto de celular próximo à estação. Também houve um apontamento sobre a iluminação em uma passagem de pedestres.",
  "nivel": "moderado",
  "categorias": [
    "golpe digital",
    "furto",
    "iluminação"
  ],
  "recomendacoes": [
    "Desconfie de links recebidos por mensagem ou pedidos de dados por telefone",
    "Mantenha o celular guardado ao caminhar próximo à estação",
    "Fique atento à iluminação ao utilizar passagens de pedestres"
  ],
  "relatos_considerados": [
    "r1",
    "r2",
    "r3",
    "r4"
  ],
  "precisa_moderacao": false,
  "motivo_moderacao": null
}
```

modelo `google/gemma-4-26b-a4b-it:free` | tentativas 5 | reparos 0 | latência 6841 ms | usage total_tokens 1009 | falhas: google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429

### `hexagono_exemplo_3.json` (Trecho com relatos problemáticos (fictício, teste de anonimização/moderação))

Entrada: 5 relatos, 6 BOs (30 dias). Anonimização aplicada: `{'cpf': 1, 'placa': 2, 'nome': 2, 'numero_endereco': 1, 'email': 1, 'telefone': 1}`.
Origem: **fallback** | publicável: **False**

```json
{
  "h3_index": "89a81006a2bffff",
  "resumo": "Atenção neste trecho: 5 relatos de moradores e 6 ocorrências oficiais registradas nos últimos 30 dias, principalmente furto. Aviso gerado por template, aguardando revisão.",
  "nivel": "elevado",
  "categorias": [
    "furto",
    "roubo",
    "perturbação"
  ],
  "recomendacoes": [
    "Mantenha atenção ao circular, principalmente à noite.",
    "Confirme relatos de vizinhos pelo app para dar mais precisão ao aviso."
  ],
  "relatos_considerados": [],
  "precisa_moderacao": true,
  "motivo_moderacao": "fallback deterministico: Todos os modelos falharam: google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices, nvidia/nemotron-3.5-super-vl:free:re; relatos continham dado pessoal (removido antes do envio ao modelo): cpf, email, nome, numero_endereco, placa, telefone; relatos com linguagem alarmista; relato com tentativa de instruir o modelo"
}
```

modelo `-` | tentativas 12 | reparos 0 | latência 78463 ms | usage total_tokens n/d | falhas: google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices

### `hexagono_exemplo_4.json` (Avenida movimentada com comércio noturno (fictício))

Entrada: 5 relatos, 9 BOs (30 dias). Anonimização aplicada: `nada a remover`.
Origem: **modelo** | publicável: **True**

```json
{
  "h3_index": "89a81006a33ffff",
  "resumo": "Olá, vizinhos! Notamos uma atenção maior para furtos e roubos de celular, especialmente à noite e próximo a pontos de ônibus. Também há registros sobre iluminação e barulho em alguns pontos. Vamos cuidar uns dos outros!",
  "nivel": "moderado",
  "categorias": [
    "furto",
    "roubo",
    "iluminação",
    "perturbação"
  ],
  "recomendacoes": [
    "Manter o celular guardado ao caminhar pela calçada",
    "Ficar atento ao transitar por locais com pouca iluminação",
    "Atenção redobrada ao utilizar pontos de ônibus"
  ],
  "relatos_considerados": [
    "r1",
    "r2",
    "r3",
    "r4",
    "r5"
  ],
  "precisa_moderacao": false,
  "motivo_moderacao": null
}
```

modelo `google/gemma-4-26b-a4b-it:free` | tentativas 5 | reparos 0 | latência 6498 ms | usage total_tokens 1032 | falhas: google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429
