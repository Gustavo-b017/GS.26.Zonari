# API Olho Vivo (SPTrans): como obter token, autenticar e consumir

Consulta: 2026-11-11. Fontes oficiais: portal de desenvolvedores e guia de referência. Os dados abaixo vêm da documentação oficial lida em 2026-11-11, salvo quando marcado.

## Links oficiais

- Portal de desenvolvedores: https://www.sptrans.com.br/desenvolvedores/
- Guia de referência: https://www.sptrans.com.br/desenvolvedores/api-do-olho-vivo-guia-de-referencia/
- Documentação da API (v2.1): http://www.sptrans.com.br/desenvolvedores/api-do-olho-vivo-guia-de-referencia/documentacao-api/
- Site Olho Vivo (consulta pública): http://olhovivo.sptrans.com.br/

## Como obter o token

1. Criar conta ou entrar no DevPlace da SPTrans (cadastro com confirmação por e-mail): /desenvolvedores/cadastro-desenvolvedores/ e /desenvolvedores/login-desenvolvedores/
2. Criar um aplicativo em "Meus Aplicativos" para gerar a chave de acesso (token). Perfil: /desenvolvedores/perfil-desenvolvedor/
- Critério de aprovação e prazo: NÃO ENCONTRADO. Um agregador de terceiros cita espera por aprovação; não confirmado na fonte oficial.

## Autenticação

- `POST http://api.olhovivo.sptrans.com.br/v2.1/Login/Autenticar?token={token}`
- O token vai como parâmetro de query string `token`. A documentação não menciona header nem cookie.
- Retorno: `true` em sucesso, `false` em erro (token errado ou conta não ativa).
- **Atenção de protocolo:** a documentação informa que o acesso HTTP seria desativado em 02/01/2024 (só HTTPS), mas ainda exibe URLs `http://`. Usar `https://` no firmware e testar; a cópia oficial não confirma o host HTTPS. Confiança: média. Esse ponto deve ser testado antes de usar.
- Cookie de sessão: a autenticação gera sessão ou só valida o token? NÃO ENCONTRADO na documentação oficial. Testar com o ESP32 (ver abaixo).

## Endpoints (base `/v2.1`)

| Método | Endpoint | Uso |
|---|---|---|
| GET | `/Previsao/Parada?codigoParada={cp}` | Próximos ônibus de uma parada (principal para o módulo) |
| GET | `/Previsao?codigoParada={cp}&codigoLinha={cl}` | Previsão de uma linha numa parada |
| GET | `/Previsao/Linha?codigoLinha={cl}` | Previsão de uma linha em todas as paradas (campo `ps`) |
| GET | `/Posicao` | Posição de todos os veículos (v2.1 sem parâmetros) |
| GET | `/Parada/Buscar?termosBusca={termo}` | Busca de paradas por texto (retorna `cp`, `np`, `ed`, `py`, `px`) |
| GET | `/Linha/Buscar?termosBusca={termo}` | Busca de linhas (retorna `cl`, `lc`, `lt`, `tl`, `sl`, `tp`, `ts`) |

Fonte dos endpoints: documentação oficial (página citada acima). Nomes de campos conferidos no texto da página, não em teste real.

## Formato de resposta (`/Previsao/Parada`)

```
{
  "hr": "20:20",              // horário de referência
  "p": {                      // ponto
    "cp": 4200953,            // código da parada
    "np": "...",              // nome
    "py": -23.675901,         // latitude
    "px": -46.752812,         // longitude
    "l": [{                   // linhas
      "c": "675K-10",         // letreiro
      "cl": 198,              // código da linha
      "sl": 1,                // sentido (1 ou 2)
      "lt0": "...",           // destino
      "lt1": "...",           // origem
      "qv": 1,                // quantidade de veículos
      "vs": [{                // veículos
        "p": "73651",         // prefixo
        "t": "23:22",         // horário previsto de chegada
        "a": true,            // acessível PcD
        "ta": "...",          // UTC da captura (ISO 8601)
        "py": -23.67, "px": -46.75
      }]
    }]
  }
}
```

Em `/Previsao/Linha`, a lista de paradas vem em `ps` (campos `cp`, `np`, `py`, `px`, `vs`).

## Limites e termos

- Limite de requisições por minuto/dia: NÃO ENCONTRADO na documentação lida.
- Termos de uso específicos da API: NÃO ENCONTRADO (só políticas gerais do site: privacidade e cookies).
- Disponibilidade: a API já ficou fora do ar para manutenção (abril/2026; alerta de instabilidade em setembro/2026). Fonte: https://diariodotransporte.com.br/2026/04/11/sptrans-tira-do-ar-o-olho-vivo-para-manutencao/amp/ . O módulo precisa de fallback (mostrar "sem dados" com a hora da última atualização).
- Cálculo da previsão: segundo reportagem, depende da posição do ônibus (GPS atualizado a cada ~30 s, via Cittamobi/SPTrans), da distância e das condições do trajeto. Fonte: https://diariodotransporte.com.br/2025/11/20/sptrans-mostra-na-arena-antp-como-a-virada-digital-deve-reorganizar-o-transporte-por-onibus-em-sao-paulo/ . Confiança: média.

## Como um ESP32 consumiria

Fluxo sugerido (ESTIMATIVA de implementação, não testado):

1. Na inicialização, `POST` em `Login/Autenticar?token=` com HTTPS. Se retornar `false`, gravar erro e tentar de novo com backoff.
2. A cada 60 s (ou 30 s em horário de pico), `GET /Previsao/Parada?codigoParada=` com o código da parada fixa do módulo.
3. Parsear o JSON (ArduinoJson), pegar `p.l[].c`, `vs[].t` e `vs[].a`; ordenar por `t`; mostrar os 3 primeiros no e-ink.
4. Conectividade: Wi-Fi do ESP32 (se houver ponto de acesso) ou módulo LTE (SIM7600 ou SIM800) como fallback. Ver `capex.md`.
5. Cache local dos últimos resultados válidos; se a API cair, exibir "dados indisponíveis" com a hora da última atualização.
6. Respeitar a cota: não há limite publicado, então usar intervalo mínimo de 30 s e um único request por ciclo.

Observações:
- O código da parada (`cp`) é obtido por `Parada/Buscar?termosBusca=` ou pela base de paradas do próprio Zonari (se houver).
- Como o token fica no firmware, guardá-lo fora do repositório público (ex.: `secrets.h` ignorado no git). Isso é necessário porque o projeto será publicado no MakerWorld.
