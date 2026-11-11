# OCR com Tesseract validado no container publicado

Status: aberto · levantado em 2026-11-11

**O que é.**
- O teste de OCR real em `app/backend/tests/moradia/test_api.py:158` é pulado sem Tesseract (`skipif`) e não rodou na máquina local.
- A imagem instala `tesseract-ocr` (`app/Dockerfile:24`) e a Visão usa as imagens de `Entregaveis/Visão.Computacional/dataset/amostra/` (ex.: `enel_00_leve.jpg`, `claro_00_leve.jpg`; caminho em `test_api.py:16`).

**Por que importa.** O caminho de comprovante (`POST /api/casa/ocr`) nunca foi exercitado com OCR real no ambiente de produção; o único teste que o cobre está pulado.

**Em jogo.** Nenhum de produto. É validação de build.

**Caminho provável.** Rodar o teste dentro da imagem, com `por.traineddata` presente.

**Como fechar.** Construir a imagem, executar `pytest` do backend dentro do container (sem pular o teste de OCR) e confirmar que o `POST /api/casa/ocr` devolve campos de endereço para uma imagem da amostra.

**Dono.** Equipe de backend.
