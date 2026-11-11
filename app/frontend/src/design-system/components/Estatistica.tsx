/** Número grande + rótulo curto (pode quebrar de linha). */
export function Estatistica({ valor, rotulo }: { valor: number | string; rotulo: string }) {
  return (
    <div className="estatistica">
      <strong className="estatistica__valor">{valor}</strong>
      <span className="estatistica__rotulo">{rotulo}</span>
    </div>
  );
}
