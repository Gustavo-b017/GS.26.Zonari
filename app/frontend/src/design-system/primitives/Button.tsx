import type { ButtonHTMLAttributes } from 'react';
import { Icon, type NomeIcone } from './Icon';
import { Spinner } from './Spinner';

export type VarianteBotao = 'primary' | 'secondary' | 'ghost' | 'danger';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: VarianteBotao;
  loading?: boolean;
  block?: boolean;
}

export function Button({
  variant = 'primary',
  loading = false,
  block = false,
  disabled,
  className,
  type = 'button',
  children,
  ...rest
}: ButtonProps) {
  const classes = ['botao', `botao--${variant}`, block && 'botao--bloco', className].filter(Boolean).join(' ');
  return (
    <button
      type={type}
      className={classes}
      disabled={disabled || loading}
      aria-busy={loading || undefined}
      {...rest}
    >
      {loading && <Spinner />}
      {children}
    </button>
  );
}

interface IconButtonProps extends Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'children'> {
  icone: NomeIcone;
  rotulo: string;
}

/** Botão só com ícone: o rotulo vira aria-label e tooltip. */
export function IconButton({ icone, rotulo, className, type = 'button', ...rest }: IconButtonProps) {
  return (
    <button
      type={type}
      className={className ? `botao botao--icone ${className}` : 'botao botao--icone'}
      aria-label={rotulo}
      title={rotulo}
      {...rest}
    >
      <Icon nome={icone} />
    </button>
  );
}
