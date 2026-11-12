# campo/: onde soltar as fotos e o link

O PDF (`relatorio/gerar.py`) procura estes arquivos **com estes nomes exatos** (JPG). Se faltar um, o PDF mostra um quadro "FOTO PENDENTE" no lugar.

## Fotos de campo (dia), nesta pasta

| Arquivo | O que fotografar |
| --- | --- |
| `ponto_longe.jpg` | O ponto de ônibus de longe, mostrando poste, placa e entorno |
| `placa_perto.jpg` | A placa de perto, com a trena ou régua encostada |
| `fixacao_poste.jpg` | Como a placa está presa ao poste (fita, abraçadeira, parafuso) |

Medidas a anotar na hora (trena; croqui em papel vale): largura e altura da placa, espessura da chapa, circunferência do poste (fita métrica em volta, na altura da placa) e altura da base da placa ao chão. Depois troque `PLACA_L`, `PLACA_A`, `PLACA_E`, `POSTE_CIRC` e `ALTURA_INSTALACAO` em `../cad/parametros.py` e rode `python gerar.py` em `../cad/`.

## Fotos do protótipo, em `prototipo/`

Kit mínimo (decisão de 2026-11-11): só `painel_frontal_tela` e `moldura_display` são fabricados (arquivos em `../fabricacao/kit_minimo/`, folha para o laboratório em `../fabricacao/folha_fabricacao.pdf`). Ordem: 1) imprimir/cortar a peça de teste de encaixe, 2) medir e ajustar, 3) fabricar as peças reais, 4) fotografar. As 3 primeiras fotos são obrigatórias, `no_poste.jpg` é opcional. Fotos de teste de encaixe são bem-vindas, mas não têm nome fixo.

| Arquivo | O que fotografar |
| --- | --- |
| `prototipo/laser.jpg` | Painel frontal cortado e gravado a laser (`painel_frontal_tela`, tela simulada) |
| `prototipo/impressao_3d.jpg` | Moldura do display impressa em 3D (`moldura_display`) |
| `prototipo/montado.jpg` | Unidade de leitura montada (painel frontal + moldura) |
| `prototipo/no_poste.jpg` | Opcional: unidade de leitura num poste (ou em bancada) ao lado do original |

## Link do MakerWorld

`makerworld_link.txt`: uma linha só, com a URL pública do modelo publicado (começa com `https://`). Sem o arquivo, o PDF mostra "LINK PENDENTE". Passo a passo da publicação: `../textos/makerworld.md`.

Depois de soltar tudo: `cd ../relatorio && python gerar.py`.
