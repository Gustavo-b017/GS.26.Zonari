# moradia (casa do morador)

Cadastro da casa por foto de comprovante (OCR da Visão), confirmação do endereço, geocodificação e pin manual. Guarda `lat`, `lng`, `h3`, `origem` da casa; visível só ao próprio usuário.

## Rotas (`api.py`, prefixo `/api/casa`, todas autenticadas)

- `POST /ocr` (multipart `imagem`): lê o comprovante, não grava nada. 413 se > 10 MB; 422 se > 25 MP (`Imagem grande demais (máx. 25 MP)`) ou se não é PNG/JPEG.
- Saídas `confirmar`, `manual` e `GET` seguem o DTO `CasaOut` (`lat, lng, h3, nivel, score, origem`, formato `casa` do contrato).
- `POST /confirmar` `{endereco, origem}`: valida (Visão) + geocodifica + grava. `origem` em `ORIGENS_CONFIRMAR` (`ocr_confirmado|ocr_corrigido|digitado`; default `ocr_confirmado`). 422 `{codigo: endereco_invalido | endereco_nao_localizado, erros}`.
- `POST /manual` `{lat, lng}`: pin no mapa; fora de SP -> 422 `{codigo: coordenada_fora_de_sp}`.
- `GET ""`: casa ou 404.

## Regras (o que quebra se mexer errado)

- `dominio.py`: bbox de SP (`BBOX_SP`), origens (`ORIGENS_OCR` = `ocr_confirmado|ocr_corrigido`; `ORIGENS_CONFIRMAR` = OCR + `digitado`, usada no `/confirmar`; `manual` só pelo pin), limite de 10 MB e `revisao()` (reforçada se confiança < 0,70 ou campo obrigatório vazio). Sem FastAPI/SQLAlchemy.
- Geocodificação fora de SP vira `endereco_nao_localizado`, mesmo se a Visão devolver ponto (ex.: Nominatim).
- `infra.py` é o único lugar que importa a Visão (`pipeline`, `geo`, `cv2`). Importações são **lazy** (dentro da função): `pipeline.ocr` exige Tesseract ao ser importado, então nada aqui pode rodar no import do app. O caminho vem de `VISAO_PATH` (padrão `<repo>/Entregaveis/Visão.Computacional`) e é adicionado com `append`.
- `ler_comprovante` devolve a saída de `/comprovantes/ocr` da Visão sem `bbox_endereco`, `intermediarios` e `texto_bruto`, com `imagem_corrigida_base64` e `revisao_reforcada`/`aviso`.
- Foto: não é gravada pelo código do contexto nem logada. Mas o Starlette faz spool do multipart em arquivo temporário acima de 1 MB (apagado ao fim da requisição), então não é "só memória".
- Limites da foto: 10 MB é aplicado no middleware do `main.py` por Content-Length (11 MB) e de novo em `ler_comprovante` (`dominio.LIMITE_IMAGEM_BYTES`). Antes do decode, `infra._dimensoes` lê largura x altura do cabeçalho PNG (IHDR) ou JPEG (SOF); > 25 MP (`LIMITE_MEGAPIXELS`) levanta `ImagemGrandeEmPixels` (422). Cabeçalho que não é PNG/JPEG = `ImagemInvalida`.
- `ImagemGrandeEmPixels` é definida em `infra.py` e importada por `api.py` (não passa por `aplicacao`, que só repassa `ler_comprovante`).
- `aplicacao.py` é a porta do contexto: `tem_casa` (usada por `identidade`), `nivel_da_casa` (usada por `circulo`), `obter_casa`, `confirmar_endereco`, `definir_manual`, `ler_comprovante`.
- `nivel_da_casa` e a saída (`nivel`, `score`) vêm de `territorio.aplicacao.score_de`, importado dentro da função (sem ciclo). Testes injetam esse módulo em `sys.modules`.
- `excluir_casa` (`DELETE /api/casa`, 204, idempotente) apaga a casa; também chamada pela exclusão de conta.
- Gravação é upsert por `usuario_id` (PK): um usuário tem no máximo uma casa; `criado_em` só é preenchido na primeira vez.

## Testes

- `tests/moradia/`: domínio sem banco; API com `client`/`banco` do `tests/conftest.py`, adaptador mockado por `monkeypatch` em `infra`. Teste com OCR real (`dataset/amostra/enel_00_leve.jpg`) é pulado sem Tesseract.
