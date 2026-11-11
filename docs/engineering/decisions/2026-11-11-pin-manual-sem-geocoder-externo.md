# Cadastro da casa: pin manual e nenhum envio de endereço a terceiros

[DECIDIDO 2026-11-11]

**Contexto.** A Visão localiza endereço só dentro de uma tabela local de 42 logradouros. Fora dela, o endereço não é localizado.

**Decisão.**
- Endereço não localizado (422 `endereco_nao_localizado`): o morador arrasta o pin no mapa e confirma (`POST /api/casa/manual` com `{lat, lng}`).
- Nenhum endereço vai a serviço externo.
- Lat/lng e h3 da casa ficam visíveis só para o próprio morador. A foto do comprovante nunca é gravada.

**Consequência e ressalva.**
- O padrão cumpre a decisão: `ZONARI_NOMINATIM` é lido apenas pela Visão e não é definido em `app/` nem em `.github/` (busca sem ocorrência).
- O código ainda permite ligar o Nominatim por env (`Entregaveis/Visão.Computacional/geo/geocodificar.py:72`). Se for ligado, o endereço sai para um serviço externo, contra esta decisão.

**Onde está no código.**
- `app/backend/zonari_api/moradia/infra.py:115-120`: `localizar` chama `geocodificar` da Visão.
- `app/backend/zonari_api/moradia/aplicacao.py:38`: `definir_manual` (pin manual).
- `Entregaveis/Visão.Computacional/geo/geocodificar.py:72-78`: fallback Nominatim, desligado por padrão.
- `app/CONTRATO.md:95-97`: fluxo e visibilidade da casa.
