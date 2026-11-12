/** Número grande + rótulo curto (pode quebrar de linha). `largo` ocupa a linha inteira da grade e engrandece o número. */
export function Estatistica({ valor, rotulo, largo }: { valor: number | string; rotulo: string; largo?: boolean }) {
  return (
    <div className={largo ? 'estatistica estatistica--largo' : 'estatistica'}>
      <strong className="estatistica__valor">{valor}</strong>
      <span className="estatistica__rotulo">{rotulo}</span>
    </div>
  );
}
