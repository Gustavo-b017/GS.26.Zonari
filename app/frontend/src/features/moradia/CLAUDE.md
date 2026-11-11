# features/moradia: cadastro da casa do morador

Tela de escolha com 3 caminhos: foto do comprovante (OCR da Visão, morador confirma/corrige), digitar o endereço, ou marcar no mapa. Contrato em `app/CONTRATO.md` (Casa do morador, `/api/casa/*`).

## Arquivos

- `CadastroCasaScreen.tsx`: tela; etapas `escolha` (3 `OpcaoCartao`) > `enviando` > `revisao` (OCR) | `digitar` | `pin` > `sucesso`. Foco vai ao `h1` a cada troca de etapa; "Voltar" em toda etapa (exceto `enviando`/`sucesso`) leva à `escolha`; na `escolha`, "Voltar" chama `aoVoltar`. Recebe `atualizando` (sem uso visual), `aoConcluir`, `aoVoltar`. Na `sucesso`: "Ver no mapa" (`location.hash = 'mapa'`; o mapa remonta, recarrega a casa e centraliza nela) e "Concluir" (volta ao perfil).
- `useCadastroCasa.ts`: estado, chamadas, mensagens de erro. `origem` = `digitado` sem OCR; com OCR, `ocr_corrigido` se algum campo mudou, senão `ocr_confirmado`. `endereco_nao_localizado` mostra "Não encontramos esse endereço..." e abre o pin; `retornoPin` guarda a etapa de onde veio ("Corrigir endereço" só aparece se não veio direto do mapa). Digitar começa com UF `SP` e cidade `São Paulo`.
- `EnderecoForm.tsx`: 7 campos do endereço (complemento opcional). Validação de obrigatório é nativa (`required`).
- `PinManual.tsx`: MapLibre (estilo CARTO Positron, centro SP) com pin fixo (`MapaFixo`, `flex: 1`: ocupa o espaço entre cabeçalho e botões; a etapa usa `.tela--cheia`); "Usar minha localização" (`navigator.geolocation`, aviso amigável se negado/indisponível) centraliza o mapa; "Minha casa é aqui" envia o centro para `POST /api/casa/manual`.
- `PinCasa.tsx`: `PinCasa({ mapa, casa })`, marker HTML do MapLibre (ancorado embaixo, ícone `casa`, cor da marca, `role=img` `aria-label="Sua casa"`, `pointer-events: none`, `z-index` 2: acima do canvas de calor). Montado por `territorio/MapaScreen` só quando `GET /api/casa` devolveu casa; recebe `mapa` por prop (evita import circular com `useMapa`). Estilo em `design-system/styles/mapa.css` (`.pin-casa*`).
- `api.ts`: endpoints `/casa/*` e `obterCasa` (404 vira `null`). Usado também por `identidade/PerfilScreen.tsx`.

## Regras e cuidados

- A foto nunca é gravada: só vai no `FormData` para `/casa/ocr`.
- `RespostaOcrCasa` (em `shared/tipos.ts`) segue o contrato da Visão; `imagem_corrigida_base64` é exibida como JPEG (formato não confirmado pela Visão).
- Erro `endereco_invalido`: `useCadastroCasa.errosDeEndereco` mapeia cada mensagem de `ApiError.erros` (texto livre da Visão, ex. "UF inválida", "campo obrigatório ausente: cep") para o campo; `EnderecoForm` mostra em `Field erro=`. Mensagem sem campo identificável vai para `Alert` no topo do formulário. Novo texto de validação na Visão pode cair no Alert geral se não casar com as regras de `campoDoErro`.
- Entrada: App.tsx abre a tela em `#casa` (botão no `PerfilScreen` e convite nas abas Círculo/Perfil).
