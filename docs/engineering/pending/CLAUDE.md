# pending

Questões abertas: falta o dono decidir ou falta construir. Cada arquivo traz o estado atual com `path:linha`, por que importa, as opções, o caminho provável, como fechar e o dono. Ao fechar: decisão vai para `decisions/` (se tiver valor próprio) ou some; o arquivo sai desta pasta.

Dados:
- **2026-11-11-dados-ssp-completos.md** — portal da SSP fora do ar; a semente do app veio da amostra (285 hexágonos).
- **2026-11-11-dados-numpy-pin.md** — `numpy==2.5.4` no `requirements.txt` do pipeline não instala no venv Python 3.11 local.

Infra e produto:
- **2026-11-11-supabase-projeto.md** — projeto `zonari` no Supabase ainda não criado; conector do Claude desconectado após troca de conta.
- **2026-11-11-azure-recursos-e-segredos.md** — recursos do Azure e segredos/variáveis do deploy ainda não cadastrados.
- **2026-11-11-genai-integracao-app.md** — o bot/aviso da IA Generativa não é chamado pelo app.
- **2026-11-11-lgpd-exclusao-de-conta.md** — não há rota para o morador excluir conta e casa.

Qualidade e segurança:
- **2026-11-11-pii-numero-por-extenso.md** — filtro da descrição não pega telefone por extenso nem "dot com".
- **2026-11-11-limite-em-memoria.md** — limitador de tentativas é por processo; com várias instâncias precisa de Redis ou gateway.
- **2026-11-11-bundle-front-1-5mb.md** — chunk principal de ~1,5 MB (MapLibre); sem code-split.
- **2026-11-11-ocr-real-no-container.md** — OCR com Tesseract não foi exercitado localmente; validar no container publicado.

Visão e IA:
- **2026-11-11-geocodificacao-42-logradouros.md** — a Visão localiza só 42 logradouros; fora disso o morador usa o pin manual.
- **2026-11-11-genai-print-04-fallback.md** — o print 04 mostra fallback por 429; a resposta real existe em outro arquivo de evidência.
