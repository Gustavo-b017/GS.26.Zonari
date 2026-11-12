# campo/: onde soltar as fotos e o link

O PDF (`relatorio/gerar.py`) procura estes arquivos **com estes nomes exatos** (JPG). Se faltar um, o PDF mostra um quadro "FOTO PENDENTE" no lugar.

## Fotos de campo (dia), nesta pasta: FEITAS em 2026-11-12

Origem: `Poste/WhatsApp Unknown 2026-11-12 at 19.34.23/` (15 JPEG; a pasta `Poste/` não é alterada, as fotos aqui são cópias). Local: R. Cardoso de Almeida, nº 414 (folha da SPTrans de 14/05/2026).

| Arquivo | O que mostra |
| --- | --- |
| `ponto_longe.jpg` | O totem de longe, com calçada, piso tátil e entorno |
| `folha_rotas.jpg` | A folha de rotas de papel de perto (nome do ponto, linhas, mapa) |
| `fixacao_totem.jpg` | A base do totem chumbada no piso (substitui `fixacao_poste.jpg`: não há poste nem placa presa) |
| `escala_lata.jpg` | Lata de energético de 473 ml (Ø66) encostada no totem: escala da profundidade |
| `adesivo_arrancado.jpg` | Adesivo arrancado e cola raspada na face do totem, com a lata ao lado |

Nomes antigos `placa_perto.jpg` e `fixacao_poste.jpg` não existem mais (o objeto é um totem). Medidas em `../cad/parametros.py` (`TOTEM_L`, `TOTEM_P`, `TOTEM_A`) são ESTIMATIVA por foto: a profundidade (90 mm) usou a lata como escala; a largura (240 mm) e a altura (2.400 mm) são menos firmes. **Pendente: medir com trena, prioridade na largura**, trocar os valores e rodar `python gerar.py` em `../cad/`.

## Fotos do protótipo, em `prototipo/`

Kit mínimo (decisão de 2026-11-11, revisado em 2026-11-12): `painel_frontal_tela`, `placa_rota` (laser) e `moldura_display` (3D), mais o teste de encaixe (arquivos em `../fabricacao/kit_minimo/`, folha para o laboratório em `../fabricacao/folha_fabricacao.pdf`). Ordem: 1) imprimir/cortar a peça de teste de encaixe, 2) medir e ajustar, 3) fabricar as peças reais, 4) fotografar. As 3 primeiras fotos são obrigatórias, `no_poste.jpg` é opcional (nome mantido). Fotos de teste de encaixe são bem-vindas, mas não têm nome fixo.

| Arquivo | O que fotografar |
| --- | --- |
| `prototipo/laser.jpg` | Painel frontal e placa de rota cortados e gravados a laser (tela simulada; placa com nome do ponto e linhas) |
| `prototipo/impressao_3d.jpg` | Moldura do display impressa em 3D (`moldura_display`) |
| `prototipo/montado.jpg` | Unidade de leitura montada (painel frontal + moldura) |
| `prototipo/no_poste.jpg` | Opcional: unidade de leitura num totem (ou em bancada) ao lado do original |

## Link do MakerWorld

`makerworld_link.txt`: uma linha só, com a URL pública do modelo publicado (começa com `https://`). Sem o arquivo, o PDF mostra "LINK PENDENTE". Passo a passo da publicação: `../textos/makerworld.md`.

Depois de soltar tudo: `cd ../relatorio && python gerar.py`.
