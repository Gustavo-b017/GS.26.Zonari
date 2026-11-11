# Localização em tempo real no círculo (atualização futura)

Status: aberto · levantado em 2026-11-11 · pedido do dono para uma versão futura (fora do MVP da GS)

**O que é.** O morador poderá **ligar o compartilhamento da própria localização em tempo real**:
- com o círculo inteiro, ou
- só com membros específicos que ele escolher;
- e poderá **excluir** um membro específico de ver a localização, sem tirá-lo do círculo.

**Conflito com o que vale hoje.** O MVP decidiu que o círculo nunca vê localização, só o nível de atenção da casa em texto (`docs/engineering/decisions/2026-11-11-circulo-membros-nivel-da-casa.md`; `app/backend/zonari_api/circulo/` nunca expõe lat/lng/h3). Quando esta pendência for construída, aquela decisão passa a valer só para quem **não** ligou o compartilhamento, e o texto de privacidade do Perfil/Círculo precisa mudar junto.

**Requisitos levantados (LGPD e segurança).**
- Desligado por padrão; liga por ação explícita, com consentimento informado e revogável a qualquer momento.
- Permissão por membro (lista de quem vê); excluir um membro corta o acesso na hora.
- Indicação visível para quem compartilha de que está compartilhando e com quem.
- Guardar só a última posição (sem histórico de trajeto), com expiração curta; nada sai do sistema.
- Autorização no backend (quem não tem permissão nunca recebe a posição), não só na tela.

**Como fechar.** Desenhar o fluxo com o dono (tela de compartilhamento + permissões por membro), registrar a decisão em `decisions/` revisando a do círculo, e implementar nos contextos `circulo` (permissões) e um novo de posição em tempo real, com review de segurança.

**Dono.** Dono do produto.
