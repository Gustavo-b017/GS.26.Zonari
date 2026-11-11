import type { ReactNode } from 'react';

/** Tom segue a escala de atenção. O texto acompanha a cor: cor nunca é o único sinal. */
export type TomBadge = 'baixo' | 'moderado' | 'elevado' | 'neutro';

export function Badge({ tom = 'neutro', children }: { tom?: TomBadge; children: ReactNode }) {
  return (
    <span className={`badge badge--${tom}`}>
      <span className="badge__ponto" aria-hidden="true" />
      {children}
    </span>
  );
}
