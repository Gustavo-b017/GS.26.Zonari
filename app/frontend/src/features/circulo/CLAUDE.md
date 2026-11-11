# features/circulo: Meu círculo de proteção

Aba "Meu círculo" (`CirculoScreen`): lista os membros mútuos com o nível de atenção da casa de cada um (texto + Badge), gera código de convite, entra com código e remove membro. Nunca mostra mapa nem localização.

## Arquivos

- `api.ts`: endpoints `/circulo/*` (convite, entrar, listar, remover).
- `useCirculo.ts`: estado da lista (`carregando | erro | ok`) e ações. Toda ação recarrega a lista, inclusive quando falha.
- `CirculoScreen.tsx`: tela; estado vazio, lista, form "Tenho um código", BottomSheet de confirmação de remoção.
- `ConviteSheet.tsx`: BottomSheet que gera um código a cada abertura (e em "Tentar de novo").
- `MembroItem.tsx`: linha do membro. Sem casa cadastrada mostra "Ainda não cadastrou a casa".

## Regras

- Erro de entrar: 404 vira "código inválido ou expirado", 409 vira "já faz parte ou é o seu próprio código". Demais erros usam a mensagem da API.
- Peças visuais usadas (`ListItem`/`Lista`, `CodigoConvite`) estão em `design-system/components`.
- Validade mostrada vem de `expira_em` da API (48 h); o front não recalcula.
