import type { Ref } from 'react';

interface ScreenHeaderProps {
  titulo: string;
  apoio?: string;
  alinhar?: 'centro' | 'esquerda';
  /** Para mover o foco ao título quando a tela troca de etapa. */
  tituloRef?: Ref<HTMLHeadingElement>;
}

export function ScreenHeader({ titulo, apoio, alinhar = 'centro', tituloRef }: ScreenHeaderProps) {
  return (
    <header className={alinhar === 'esquerda' ? 'cabecalho cabecalho--esquerda' : 'cabecalho'}>
      <h1 ref={tituloRef} tabIndex={tituloRef ? -1 : undefined}>
        {titulo}
      </h1>
      {apoio && <p className="cabecalho__apoio">{apoio}</p>}
    </header>
  );
}
