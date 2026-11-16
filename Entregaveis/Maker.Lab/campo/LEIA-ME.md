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

## Medição com trena, em `campo/` (2026-11-16)

O dono mediu o totem com trena: face larga (frontal, onde ficam folha, ícones e adesivo arrancado) 250 mm, face estreita 66 mm, altura 2.400 mm. Entram no relatório (`relatorio/modelo.md`) como evidência das medidas do CAD.

| Arquivo | O que mostra |
| --- | --- |
| `trena_face_frontal.png` | Trena na face larga (frontal), 250 mm, com o adesivo arrancado |
| `trena_face_estreita.png` | Trena na face estreita, ~66 mm |
| `trena_face_estreita_2.png` | Segunda foto da face estreita |
| `trena_profundidade.png` | Medida da profundidade (print de visualizador de foto) |
| `trena_altura.png` | Trena na marca de 240 cm, altura do totem |

Nomes antigos `placa_perto.jpg` e `fixacao_poste.jpg` não existem mais (o objeto é um totem). Medidas em `../cad/parametros.py` (`TOTEM_L` 250, `TOTEM_P` 66, `TOTEM_A` 2.400) são MEDIDAS COM TRENA (2026-11-16). A estimativa por foto com a lata (`escala_lata.jpg`, 90 mm de profundidade) estava errada em 24 mm; a foto fica só como registro do campo.

## Fotos da maquete 1:10, em `prototipo/`

[DECIDIDO 2026-11-12] O fabricado é a maquete 1:10 (arquivos em `../fabricacao/maquete/`, parâmetros em `../fabricacao/maquete/LEIA-ME.txt`, folha para o laboratório em `../fabricacao/folha_fabricacao.pdf`). Ordem: 1) cortar o `teste_encaixe_maq`, 2) imprimir o kit e cortar as chapas (1,5 mm), 3) montar, 4) fotografar. As 4 primeiras fotos são obrigatórias, `no_totem.jpg` é opcional. Fotos de teste de encaixe são bem-vindas, mas não têm nome fixo.

| Arquivo | O que fotografar |
| --- | --- |
| `prototipo/laser.jpg` | Chapas cortadas e gravadas a laser (placa de rota gravada, chapa traseira, chapéu, chapas verticais) |
| `prototipo/impressao_3d.jpg` | Kit impresso em 3D (totem, display, eletrônica, LED/PIR, espelho) |
| `prototipo/montado.jpg` | Maquete montada com pinos, de frente e de trás |
| `prototipo/maquete_completa.jpg` | Monobloco `maquete_completa.stl` impresso |
| `prototipo/no_totem.jpg` | Opcional: maquete ao lado da foto do totem real |

## Link do MakerWorld

`makerworld_link.txt`: uma linha só, com a URL pública do modelo publicado (começa com `https://`). Sem o arquivo, o PDF mostra "LINK PENDENTE". Passo a passo da publicação: `../textos/makerworld.md`.

Depois de soltar tudo: `cd ../relatorio && python gerar.py`.
