# decisions

Decisões fechadas pelo dono do produto. Cada arquivo traz título, `[DECIDIDO AAAA-MM-DD]`, contexto, o que foi decidido e onde está no código. Nunca reabrir sem o dono.

- **2026-11-11-arquitetura-mvp.md** — um container no Azure App Service (FastAPI serve a API e o React), Postgres do Supabase só como banco, auth JWT própria com papéis morador/operador.
- **2026-11-11-ddd-e-design-system.md** — backend em DDD (5 contextos x 4 camadas, regras de dependência) e front por feature com design system único.
- **2026-11-11-paleta-de-atencao.md** — escala contínua verde → amarelo → vermelho para o score, substituindo a regra "sem vermelho" do PoC; vocabulário "atenção".
- **2026-11-11-score-e-nivel.md** — score = percentil da gold + 0,08 por ponto confirmado ativo, 0,12 com morador verificado (máx. 1); cortes 0,5 e 0,9.
- **2026-11-14-peso-morador-verificado.md** — ponto confirmado com autor/confirmador morador verificado (casa por OCR, raio k=1) vale 0,12 em vez de 0,08; `PESO_MORADOR = 1,5` e `RAIO_MORADOR_K = 1` iniciais.
- **2026-11-11-agrupamento-e-gravidade.md** — mesmo tipo a 50 m vira confirmação; gravidade por número de confirmações; cluster de pins; calor agregado por zoom com máximo.
- **2026-11-11-circulo-membros-nivel-da-casa.md** — convite por código de 6 caracteres; o círculo vê o nível da casa em texto (revisada pela decisão de localização ao vivo).
- **2026-11-11-localizacao-ao-vivo-no-circulo.md** — posição ao vivo só para membros escolhidos (allowlist), desligada por padrão, última posição com TTL de 120 s; revisa "círculo nunca vê localização".
- **2026-11-11-pin-manual-sem-geocoder-externo.md** — endereço não localizado → o morador arrasta o pin; nenhum endereço vai a serviço externo; lat/lng da casa visíveis só ao dono.
- **2026-11-11-deploy-ghcr-app-service-b1.md** — GitHub Actions → GHCR → Azure App Service B1 em East US (motivo: política de regiões da assinatura), com kill switch `ZONARI_DEPLOY_ATIVO`.
- **2026-11-13-deploy-a-cada-commit-main.md** — todo push na `main` testa, publica e faz deploy no App Service; o kill switch pausa o deploy sem tocar no código.
- **2026-11-11-entrega-genai-link-da-pasta.md** — entrega de Generative AI é o link do repositório na pasta `Entregaveis/IA.Generativa`, com prints reais; confirmado pelo enunciado do portal (14/11); print 04 fica como evidência de fallback.
- **2026-11-11-ods-e-recorte-geografico.md** — ODS declarados 9 e 11; o recorte é o hexágono H3 res 9 e os pontos de atenção dentro dele, nunca quarteirão ou bairro inteiro.
- **2026-11-11-supabase-schema-privado.md** — projeto `zonari` (FIAP, free, sa-east-1); tabelas no schema `zonari`, fora da Data API, sem acesso de `anon`/`authenticated`.
- **2026-11-12-genai-integracao-app.md** — aviso por hexágono sob demanda com cache de 24 h (invalida com relato novo) e chat de dúvidas só para morador logado, via contexto `ia` do backend.
- **2026-11-13-limitador-em-memoria.md** — limitador de tentativas fica em memória enquanto houver uma instância; migra para Redis ou gateway só ao escalar.
- **2026-11-13-lgpd-exclusao-anonimizar.md** — exclusão de conta e de casa com anonimização (pontos ficam sem autor); lat/lng exatos da casa mantidos, nunca expostos a outros moradores.
- **2026-11-11-maker-modulo-ponto-onibus.md** — Maker Lab: redesign do totem de ônibus com unidade de leitura e-ink e unidade solar no topo; kit mínimo de fabricação, controlador CN3791; QR e luminária descartados. Revisto em 12/11 (totem independente, maquete 1:10).
- **2026-11-14-sem-caminhos-absolutos.md** — projeto roda em qualquer máquina após clonar: sem caminho absoluto em código ou doc; CI falha se aparecer.
- **2026-11-14-entrega-individual.md** — projeto entregue por uma pessoa só (Gustavo): vídeo com o autor em todos os blocos, sem divisão de falas nem "grupo" nos documentos.
- **2026-11-14-pre-entrega-pacote.md** — `Pre.Entrega/` guarda só os arquivos de correção soltos (sem zip nem `.md`; checklist em `docs/entregas/<Disciplina>.md`), gerado por `scripts/preparar_entrega.py`; fonte fica em `Entregaveis/` e nunca move; `Entregue/` é só do dono.
