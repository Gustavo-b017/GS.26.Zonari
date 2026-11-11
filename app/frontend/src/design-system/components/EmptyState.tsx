import type { ReactNode } from 'react';
import { Icon, type NomeIcone } from '../primitives/Icon';

interface EmptyStateProps {
  icone: NomeIcone;
  titulo: string;
  texto?: string;
  acao?: ReactNode;
}

export function EmptyState({ icone, titulo, texto, acao }: EmptyStateProps) {
  return (
    <div className="vazio">
      <Icon nome={icone} className="vazio__icone" />
      <h2 className="vazio__titulo">{titulo}</h2>
      {texto && <p className="vazio__texto">{texto}</p>}
      {acao}
    </div>
  );
}
