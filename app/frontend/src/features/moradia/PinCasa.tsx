import { useEffect, useState } from 'react';
import { createPortal } from 'react-dom';
import { Marker, type Map as MapaGl } from 'maplibre-gl';
import { Icon } from '../../design-system';
import type { Casa } from '../../shared/tipos';

/** Marker da casa do morador: ícone de casa na cor da marca, ancorado na ponta. Só o próprio morador recebe a casa. */
export function PinCasa({ mapa, casa }: { mapa: MapaGl; casa: Pick<Casa, 'lat' | 'lng'> }) {
  const [el] = useState(() => {
    const e = document.createElement('div');
    e.className = 'pin-casa';
    e.setAttribute('role', 'img');
    e.setAttribute('aria-label', 'Sua casa');
    return e;
  });

  useEffect(() => {
    const m = new Marker({ element: el, anchor: 'bottom' }).setLngLat([casa.lng, casa.lat]).addTo(mapa);
    return () => {
      m.remove();
    };
  }, [mapa, el, casa.lat, casa.lng]);

  return createPortal(
    <span className="pin-casa__corpo">
      <Icon nome="casa" />
    </span>,
    el,
  );
}
