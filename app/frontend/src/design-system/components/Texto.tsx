import type { ReactNode } from 'react';
import { Icon, type NomeIcone } from '../primitives/Icon';

/** Texto de apoio pequeno e suave, alinhado à esquerda, com ícone opcional. */
export function Texto({ icone, children }: { icone?: NomeIcone; children: ReactNode }) {
  return (
    <p className="texto-apoio">
      {icone && <Icon nome={icone} />}
      <span>{children}</span>
    </p>
  );
}
