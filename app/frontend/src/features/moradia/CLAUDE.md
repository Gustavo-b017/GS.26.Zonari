# features/moradia: cadastro da casa do morador

Foto do comprovante -> OCR da Visão -> morador confirma/corrige o endereço -> casa salva (ou pin manual). Contrato em `app/CONTRATO.md` (Casa do morador, `/api/casa/*`).

## Arquivos

- `CadastroCasaScreen.tsx`: tela; etapas `foto` > `enviando` > `revisao` > `sucesso`, ou `pin` quando `endereco_nao_localizado`. Recebe `atualizando`, `aoConcluir`, `aoVoltar`.
- `useCadastroCasa.ts`: estado da tela, chamadas, mensagens de erro (413/422 do OCR). `origem` = `ocr_corrigido` se algum campo mudou em relação ao OCR, senão `ocr_confirmado`.
- `EnderecoForm.tsx`: 7 campos do endereço (complemento opcional). Validação de obrigatório é nativa (`required`).
- `PinManual.tsx`: MapLibre (estilo CARTO Positron, centro SP) com pin fixo no centro; "Minha casa é aqui" envia o centro para `POST /api/casa/manual`.
- `api.ts`: endpoints `/casa/*` e `obterCasa` (404 vira `null`). Usado também por `identidade/PerfilScreen.tsx`.

## Regras e cuidados

- A foto nunca é gravada: só vai no `FormData` para `/casa/ocr`.
- `RespostaOcrCasa` (em `shared/tipos.ts`) segue o contrato da Visão; `imagem_corrigida_base64` é exibida como JPEG (formato não confirmado pela Visão).
- Erro `endereco_invalido`: `useCadastroCasa.errosDeEndereco` mapeia cada mensagem de `ApiError.erros` (texto livre da Visão, ex. "UF inválida", "campo obrigatório ausente: cep") para o campo; `EnderecoForm` mostra em `Field erro=`. Mensagem sem campo identificável vai para `Alert` no topo do formulário. Novo texto de validação na Visão pode cair no Alert geral se não casar com as regras de `campoDoErro`.
- Entrada: App.tsx abre a tela em `#casa` (botão no `PerfilScreen` e convite nas abas Círculo/Perfil).
