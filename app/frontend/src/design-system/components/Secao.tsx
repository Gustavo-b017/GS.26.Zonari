import type { ReactNode } from 'react';

/** Seção com título (h2) e contagem opcional: "Membros · 2". */
export function Secao({ titulo, contagem, children }: { titulo: string; contagem?: number; children: ReactNode }) {
  return (
    <section className="secao">
      <h2 className="secao__titulo">{contagem === undefined ? titulo : `${titulo} · ${contagem}`}</h2>
      {children}
    </section>
  );
}
