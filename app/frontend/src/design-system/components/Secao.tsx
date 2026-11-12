import type { ReactNode } from 'react';

/** Seção com título e contagem opcional: "Membros · 2". `nivel` 3 quando já há um h2 acima (ex.: dentro de BottomSheet). */
export function Secao({
  titulo,
  contagem,
  nivel = 2,
  children,
}: {
  titulo: string;
  contagem?: number;
  nivel?: 2 | 3;
  children: ReactNode;
}) {
  const Titulo = nivel === 3 ? 'h3' : 'h2';
  return (
    <section className="secao">
      <Titulo className="secao__titulo">{contagem === undefined ? titulo : `${titulo} · ${contagem}`}</Titulo>
      {children}
    </section>
  );
}
