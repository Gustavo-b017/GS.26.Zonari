import type { ReactNode } from 'react';
import type { TomBadge } from '../primitives/Badge';

const NIVEL: Record<TomBadge, number> = { neutro: 0, baixo: 1, moderado: 2, elevado: 3 };

/** Cabeçalho do detalhe: nível de atenção em destaque (texto + medidor de 3 segmentos), local e apoio opcional. */
export function NivelDestaque({
  tom,
  rotulo,
  local,
  children,
}: {
  tom: TomBadge;
  rotulo: string;
  local?: string | null;
  children?: ReactNode;
}) {
  return (
    <div className={`nivel nivel--${tom}`}>
      {local && <span className="nivel__local">{local}</span>}
      <strong className="nivel__titulo">{rotulo}</strong>
      <span className="nivel__medidor" aria-hidden="true">
        {[1, 2, 3].map((n) => (
          <span key={n} className={n <= NIVEL[tom] ? 'nivel__seg nivel__seg--on' : 'nivel__seg'} />
        ))}
      </span>
      {children && <p className="nivel__apoio">{children}</p>}
    </div>
  );
}
