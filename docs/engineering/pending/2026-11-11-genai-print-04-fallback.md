# Print 04 da IA Generativa mostra fallback

Status: aberto · levantado em 2026-11-11

**O que é.**
- `Entregaveis/IA.Generativa/evidencias/prints/04_aviso_anonimizacao.png` mostra o aviso do `hexagono_exemplo_3.json` em fallback, por 429 dos modelos gratuitos (`evidencias/prints.py:28` define o cenário).
- A resposta real do modelo para esse hexágono está em `Entregaveis/IA.Generativa/evidencias/execucao_2026-11-11_avisos_2.md:71-74` (`Origem: modelo`, `publicável: False`, por dado pessoal e injeção).
- `Entregaveis/IA.Generativa/evidencias/prints.py:81` aceita nome de cenário como filtro.

**Por que importa.** O print é a evidência visual da anonimização; hoje ele mostra o fallback, e não o comportamento do modelo.

**Em jogo.** Nenhum de produto. Depende da disponibilidade dos modelos gratuitos.

**Caminho provável.** Regerar o print quando os modelos responderem.

**Como fechar.** No diretório `Entregaveis/IA.Generativa`, com chave configurada: `python -m evidencias.prints 04_aviso_anonimizacao`. Conferir que o print mostra `Origem: modelo`; se não, manter o pendente.

**Tentativa em 2026-11-13.** `python -m evidencias.prints 04_aviso_anonimizacao` (3 tentativas): `origem=fallback` (429 do `google/gemma-4-26b-a4b-it:free` e resposta vazia do `nvidia/nemotron-3.5-super-vl:free`). PNG não substituído; segue o de 12/11.

**Dono.** Equipe de IA Generativa.
