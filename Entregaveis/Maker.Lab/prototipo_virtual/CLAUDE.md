# prototipo_virtual

Protótipo virtual colorido da maquete 1:10 [DECIDIDO 2026-11-17: a impressão pelo aluno foi dispensada pelo professor; o aluno mostra o projeto "funcionando" sem imprimir]. `prototipo_virtual.html` é autossuficiente (abre por duplo clique, `file://`, sem rede): template, three.js, GLB em base64, texturas e simulação ficam dentro do próprio HTML.

## Regerar

1. `cad/.venv/Scripts/python cad/gerar.py` gera `maquete_colorida.glb` aqui (peças separadas da maquete, 1 nó por peça; `cad/maquete_cores.py`).
2. `cad/.venv/Scripts/python prototipo_virtual/gerar.py` monta `prototipo_virtual.html` a partir de `src/` + `vendor/` + GLB (sem dependência nova).
3. Prints do PDF (`prints/`, 390 x 844): tirados à mão no navegador; o relatório lê `01_frente_placa`, `02_tras_tela`, `03_topo_chapeu`, `04_diagonal`, `05_legenda`, `06_peca_isolada`. `prints_cad/` é cópia dos `Prints.3D` do dono (não mexer).

## Mapa

- `src/template.html`: layout mobile-first e CSS (tokens copiados de `app/frontend/src/design-system/tokens.css`).
- `src/sim.js`: linhas REAIS da folha da SPTrans (`campo/folha_rotas.jpg`) e contagem de chegadas (sem DOM; teste: `node src/teste_sim.js`).
- `src/texturas.js`: canvas da placa de rota (mesmo texto/layout de `cad/maquete_laser.py:placa_rota`; só o "zonari" na margem é virtual) e da tela e-ink 800x480.
- `src/app.js`: cena, câmera, legenda, destaque por clique, flash de refresh, LED/PIR.
- `vendor/three.bundle.js`: three r170 + OrbitControls + GLTFLoader (MIT), gerado com `npx esbuild vendor/entry.js --bundle --minify --format=iife --global-name=ZT --legal-comments=none` (instalar `three@0.170.0`; recolocar o cabeçalho de licença no topo).

## O que quebra se mexer errado

- Cores, nós e legenda vêm de `cad/maquete_cores.py:COMPONENTES`; renomear nó lá exige o mesmo nome em `app.js` (`placa_rota`, `tela_display`, `led_ponto` são usados pelo código).
- A tela e a placa são planos colados nas faces `-X` e `+X` dos nós `tela_display` e `placa_rota`; mudar a orientação do modelo no CAD inverte as texturas.
- Intervalos fora do pico (a folha não traz) são premissa da simulação (maior intervalo); o LED de ~30 s vem de `textos/energia.md` (ESTIMATIVA). Não há firmware.
- Trocar o HTML sem rodar o passo 2: o arquivo antigo continua com o modelo antigo.
- Cópia hospedada: `gerar.py` também escreve `app/frontend/public/v/maquete-6ebb00a0/index.html` (rota pública não listada `/v/maquete-6ebb00a0/`; CSP própria em `app/backend/zonari_api/main.py`). Regerou o HTML, commite a cópia junto.
