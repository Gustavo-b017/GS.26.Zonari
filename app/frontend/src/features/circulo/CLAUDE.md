# features/circulo: Meu círculo

Aba "Meu círculo" (`CirculoScreen`), de cima para baixo: `ScreenHeader` à esquerda, `Nota` "Seus membros ainda não veem..." (só sem casa, link `#casa`), Card "Convide quem você ama" ("Gerar código de convite" + ghost "Tenho um código"), seção "Membros · N" (avatar, nome, Badge de atenção ou "Ainda não cadastrou a casa", IconButton remover), seção "Compartilhar minha localização" (só com ≥1 membro), nota de privacidade com cadeado.

## Arquivos

- `api.ts`: endpoints `/circulo/*` (convite, entrar, listar, remover).
- `useCirculo.ts`: estado da lista (`carregando | erro | ok`), `semCasa` (via `obterCasa` de moradia; falha = não mostra a Nota) e ações. Toda ação recarrega a lista, inclusive quando falha.
- `CirculoScreen.tsx`: tela; vazio é uma linha de `Texto` na seção; BottomSheet "Entrar em um círculo" (campo de código) e BottomSheet de confirmação de remoção.
- `CompartilharLocalizacao.tsx`: Card com `Interruptor` mestre "Todo o círculo" e um por membro ("Vê sua localização"/"Não vê"), via `useCompartilhamento` (`features/localizacao`; `definir(ids)` grava a lista inteira). Primeira vez (lista vazia) abre BottomSheet de consentimento (posição atual, ~20 s, sem trajeto, expira em 2 min) antes de gravar. Desligar um membro não o remove do círculo. Membro novo não entra automático. 422 vira "não está mais no seu círculo" + recarrega; outros erros mostram a mensagem da API. Interruptores desabilitados enquanto grava.
- `ConviteSheet.tsx`: BottomSheet que gera um código a cada abertura (e em "Tentar de novo").
- `MembroItem.tsx`: linha do membro (Avatar + IconButton "x" com aria-label). Sem casa cadastrada mostra "Ainda não cadastrou a casa".

## Regras

- Erro de entrar: 404 vira "código inválido ou expirado", 409 vira "já faz parte ou é o seu próprio código". Demais erros usam a mensagem da API.
- Peças visuais usadas (`ListItem`/`Lista`, `CodigoConvite`, `Avatar`, `Nota`, `Secao`, `Texto`) estão em `design-system/components`.
- Validade mostrada vem de `expira_em` da API (48 h); o front não recalcula.
