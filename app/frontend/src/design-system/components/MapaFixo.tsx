import type { Ref } from 'react';
import { Icon } from '../primitives/Icon';

/** Moldura de mapa com pin fixo no centro: o mapa se move por baixo do pin. */
export function MapaFixo({ ref, rotulo }: { ref: Ref<HTMLDivElement>; rotulo: string }) {
  return (
    <div className="mapa-fixo" role="region" aria-label={rotulo}>
      <div ref={ref} className="mapa-fixo__mapa" />
      <span className="mapa-fixo__pin" aria-hidden="true">
        <Icon nome="pin" />
      </span>
    </div>
  );
}
