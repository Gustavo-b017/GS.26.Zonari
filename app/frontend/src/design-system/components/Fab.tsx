import type { ButtonHTMLAttributes } from 'react';
import { Icon, type NomeIcone } from '../primitives/Icon';

interface FabProps extends Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'children'> {
  icone: NomeIcone;
  rotulo: string;
}

/** Botão flutuante com ícone e texto, no canto inferior direito do palco do mapa. */
export function Fab({ icone, rotulo, className, type = 'button', ...rest }: FabProps) {
  return (
    <button type={type} className={className ? `fab ${className}` : 'fab'} {...rest}>
      <Icon nome={icone} />
      {rotulo}
    </button>
  );
}
