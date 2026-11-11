import type { ReactNode } from 'react';

/** Lista sem marcadores. Cada item vai dentro de um Card ou de uma tela. */
export function Lista({ children }: { children: ReactNode }) {
  return <ul className="lista">{children}</ul>;
}

/** Linha de lista: título, apoio opcional (texto ou Badge) e ação à direita. */
export function ListItem({
  titulo,
  apoio,
  acao,
  avatar,
}: {
  titulo: string;
  apoio?: ReactNode;
  acao?: ReactNode;
  avatar?: ReactNode;
}) {
  return (
    <li className="lista__item">
      {avatar}
      <div className="lista__texto">
        <span className="lista__titulo">{titulo}</span>
        {apoio && <span className="lista__apoio">{apoio}</span>}
      </div>
      {acao}
    </li>
  );
}
