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

| Arquivo | O que fotografar |
| --- | --- |
| `prototipo/laser.jpg` | Peças cortadas a laser (painel frontal com display gravado, placa redesenhada, disco do espelho) |
| `prototipo/impressao_3d.jpg` | Peças impressas em 3D |
| `prototipo/montado.jpg` | Módulo montado |
| `prototipo/no_poste.jpg` | Módulo num poste (ou em bancada) ao lado do original |

## Link do MakerWorld

`makerworld_link.txt`: uma linha só, com a URL pública do modelo publicado (começa com `https://`). Sem o arquivo, o PDF mostra "LINK PENDENTE".

Depois de soltar tudo: `cd ../relatorio && python gerar.py`.
