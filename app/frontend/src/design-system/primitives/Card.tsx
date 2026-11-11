import type { HTMLAttributes } from 'react';

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  titulo?: string;
}

export function Card({ className, titulo, children, ...rest }: CardProps) {
  return (
    <div className={className ? `cartao ${className}` : 'cartao'} {...rest}>
      {titulo && <h2 className="cartao__titulo">{titulo}</h2>}
      {children}
    </div>
  );
}
