import type { ReactNode } from 'react';

/** Mensagem de conversa: `minha` alinha à direita, a outra à esquerda. `rodape` é texto de apoio (ex.: fontes). */
export function Balao({ minha, children, rodape }: { minha?: boolean; children: ReactNode; rodape?: ReactNode }) {
  return (
    <div className={minha ? 'balao balao--minha' : 'balao'}>
      <p className="balao__texto">{children}</p>
      {rodape && <p className="balao__rodape">{rodape}</p>}
    </div>
  );
}
