# Geocodificação limitada a 42 logradouros

Status: aberto · levantado em 2026-11-11

**O que é.**
- A Visão localiza endereço só pela tabela local de 42 logradouros (`Entregaveis/Visão.Computacional/README.md:110`; `geo/logradouros.py`). Fora dela o endereço vira `endereco_nao_localizado`.
- O app trata isso com o pin manual (`app/CONTRATO.md:96`; `app/backend/zonari_api/moradia/aplicacao.py:38`).
- O fallback Nominatim existe no código, desligado por padrão (`Entregaveis/Visão.Computacional/geo/geocodificar.py:72`).

**Por que importa.** A maioria dos moradores precisa do pin manual, e a localização automática cobre pouco da cidade.

**Em jogo.** Ligar o Nominatim (`ZONARI_NOMINATIM=1`) envia logradouro, número, cidade e UF a um serviço externo, o que contraria `docs/engineering/decisions/2026-11-11-pin-manual-sem-geocoder-externo.md`. Um serviço pago com CEP é a outra opção citada no README da Visão (:110), também externa. Manter o pin manual é a opção coerente com a decisão atual.

**Caminho provável.** Manter o pin manual; ampliar a tabela local só se o dono quiser cobertura maior.

**Como fechar.** Dono escolhe: (a) manter e ampliar a tabela local, ou (b) aceitar envio a serviço externo e registrar isso como nova decisão, revisando a decisão de pin manual.

**Dono.** Dono do produto (decisão de privacidade) e equipe da Visão (tabela).
