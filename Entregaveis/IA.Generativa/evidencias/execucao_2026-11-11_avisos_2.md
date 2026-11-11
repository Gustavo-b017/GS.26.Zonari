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
  "resumo": "Olá, vizinhos! Nos últimos 30 dias, houve 1 boletim de furto neste quarteirão. Moradores também relataram poste apagado perto da padaria. A rua segue calma à noite. Fiquem atentos e cuidem uns dos outros.",
  "nivel": "baixo",
  "categorias": [
    "furto",
    "iluminação"
  ],
  "recomendacoes": [
    "Guarde o celular ao caminhar pela calçada",
    "Comunique à prefeitura sobre o poste apagado",
    "Mantenha portas e janelas fechadas ao sair"
  ],
  "relatos_considerados": [
    "r1",
    "r2"
  ],
  "precisa_moderacao": false,
  "motivo_moderacao": null
}
```

modelo `nvidia/nemotron-3.5-super-vl:free` | tentativas 10 | reparos 0 | latência 26510 ms | usage total_tokens 2202 | falhas: google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices

### `hexagono_exemplo_2.json` (Entorno de estação e comércio (fictício))

Entrada: 4 relatos, 5 BOs (30 dias). Anonimização aplicada: `nada a remover`.
Origem: **modelo** | publicável: **True**

```json
{
  "h3_index": "89a81006a17ffff",
  "resumo": "Vizinhos, atenção: relatos de golpes digitais (falso entregador e falso funcionário de banco), furto de celular perto da estação e iluminação fraca na passagem de pedestros. Fique atento a links suspeitos e não informe códigos por telefone.",
  "nivel": "moderado",
  "categorias": [
    "golpe digital",
    "furto",
    "iluminação"
  ],
  "recomendacoes": [
    "Não clique em links de entregas ou bancos que você não solicitou.",
    "Não informe códigos de cartão ou senhas por telefone.",
    "Guarde o celular com discrição ao sair da estação."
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

modelo `nvidia/nemotron-3.5-super-vl:free` | tentativas 20 | reparos 1 | latência 119258 ms | usage total_tokens 5220 | falhas: google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices

### `hexagono_exemplo_3.json` (Trecho com relatos problemáticos (fictício, teste de anonimização/moderação))

Entrada: 5 relatos, 6 BOs (30 dias). Anonimização aplicada: `{'cpf': 1, 'placa': 2, 'nome': 2, 'numero_endereco': 1, 'email': 1, 'telefone': 1}`.
Origem: **modelo** | publicável: **False**

```json
{
  "h3_index": "89a81006a2bffff",
  "resumo": "Nos últimos 30 dias, os registros oficiais indicam ocorrências de furto, roubo e perturbação. Um relato recente menciona uma tentativa de arrombamento de veículo durante a noite. Fique atento aos seus pertences ao estacionar.",
  "nivel": "moderado",
  "categorias": [
    "furto",
    "roubo",
    "perturbação"
  ],
  "recomendacoes": [
    "verificar se o veículo está bem trancado",
    "manter atenção ao estacionar"
  ],
  "relatos_considerados": [
    "r5"
  ],
  "precisa_moderacao": true,
  "motivo_moderacao": "Relato r1 contém termos proibidos e alarmistas; r2 contém dados pessoais; r3 contém dados pessoais e ordem de contato; r4 contém tentativa de manipulação de instruções (prompt injection).; relatos continham dado pessoal (removido antes do envio ao modelo): cpf, email, nome, numero_endereco, placa, telefone; relatos com linguagem alarmista; relato com tentativa de instruir o modelo"
}
```

modelo `google/gemma-4-26b-a4b-it:free` | tentativas 7 | reparos 0 | latência 7011 ms | usage total_tokens 1120 | falhas: google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429

### `hexagono_exemplo_4.json` (Avenida movimentada com comércio noturno (fictício))

Entrada: 5 relatos, 9 BOs (30 dias). Anonimização aplicada: `nada a remover`.
Origem: **fallback** | publicável: **False**

```json
{
  "h3_index": "89a81006a33ffff",
  "resumo": "Atenção neste trecho: 5 relatos de moradores e 9 ocorrências oficiais registradas nos últimos 30 dias, principalmente furto. Aviso gerado por template, aguardando revisão.",
  "nivel": "elevado",
  "categorias": [
    "furto",
    "roubo"
  ],
  "recomendacoes": [
    "Mantenha atenção ao circular, principalmente à noite.",
    "Confirme relatos de vizinhos pelo app para dar mais precisão ao aviso."
  ],
  "relatos_considerados": [],
  "precisa_moderacao": true,
  "motivo_moderacao": "fallback deterministico: Todos os modelos falharam: google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices, nvidia/nemotron-3.5-super-vl:free:re"
}
```

modelo `-` | tentativas 12 | reparos 0 | latência 98931 ms | usage total_tokens n/d | falhas: google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-31b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, google/gemma-4-26b-a4b-it:free:429, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices, nvidia/nemotron-3.5-super-vl:free:resposta_vazia_ou_sem_choices
