interface ScreenHeaderProps {
  titulo: string;
  apoio?: string;
  alinhar?: 'centro' | 'esquerda';
}

export function ScreenHeader({ titulo, apoio, alinhar = 'centro' }: ScreenHeaderProps) {
  return (
    <header className={alinhar === 'esquerda' ? 'cabecalho cabecalho--esquerda' : 'cabecalho'}>
      <h1>{titulo}</h1>
      {apoio && <p className="cabecalho__apoio">{apoio}</p>}
    </header>
  );
}
