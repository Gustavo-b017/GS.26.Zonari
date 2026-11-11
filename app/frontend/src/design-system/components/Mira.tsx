import { Icon } from '../primitives/Icon';

/** Mira fixa no centro do palco do mapa: o ponto sob a ponta do pin é o local escolhido. */
export function Mira() {
  return (
    <span className="mira" aria-hidden="true">
      <Icon nome="pin" />
    </span>
  );
}
