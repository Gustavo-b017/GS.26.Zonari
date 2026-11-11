export function ScreenHeader({ titulo, apoio }: { titulo: string; apoio?: string }) {
  return (
    <header className="cabecalho">
      <h1>{titulo}</h1>
      {apoio && <p className="cabecalho__apoio">{apoio}</p>}
    </header>
  );
}
