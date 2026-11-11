import type { ReactNode } from 'react';
import { Icon } from '../primitives/Icon';

export type TomAlerta = 'erro' | 'atencao' | 'info';

/** Erro é anunciado de imediato (role=alert); os demais, como status. */
export function Alert({ tom = 'info', children }: { tom?: TomAlerta; children: ReactNode }) {
  return (
    <div className={`alerta alerta--${tom}`} role={tom === 'erro' ? 'alert' : 'status'}>
      <Icon nome={tom === 'info' ? 'info' : 'alerta'} />
      <div>{children}</div>
    </div>
  );
}
