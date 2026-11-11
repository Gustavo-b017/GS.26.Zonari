import type { ReactNode } from 'react';
import { Icon } from '../primitives/Icon';

/** Aviso compacto de uma linha (texto + ação opcional), mais leve que o Alert. */
export function Nota({ children, acao }: { children: ReactNode; acao?: ReactNode }) {
  return (
    <div className="nota" role="status">
      <Icon nome="info" />
      <p className="nota__texto">{children}</p>
      {acao}
    </div>
  );
}
