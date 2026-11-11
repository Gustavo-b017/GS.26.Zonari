import type { ReactNode, RefObject } from 'react';

interface MapaPalcoProps {
  /** Div onde o MapLibre é montado. */
  baseRef: RefObject<HTMLDivElement | null>;
  /** Canvas de desenho sobreposto ao mapa (não recebe toque). */
  calorRef: RefObject<HTMLCanvasElement | null>;
  /** Legenda e avisos, empilhados no topo à esquerda. */
  children?: ReactNode;
}

/** Tela cheia do mapa: base + canvas de calor + camada de controles. */
export function MapaPalco({ baseRef, calorRef, children }: MapaPalcoProps) {
  return (
    <main className="mapa">
      <div ref={baseRef} className="mapa__base" />
      <canvas ref={calorRef} className="mapa__calor" aria-hidden="true" />
      <div className="mapa__sobre">{children}</div>
    </main>
  );
}
