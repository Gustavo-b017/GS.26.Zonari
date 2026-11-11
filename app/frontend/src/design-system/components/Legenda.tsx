interface LegendaProps {
  titulo: string;
  /** Rótulos dos extremos da barra (ex.: baixa, elevada). */
  de: string;
  ate: string;
  /** Valor CSS de `background` da barra. */
  gradiente: string;
}

/** Legenda compacta de escala contínua. Lida por leitor de tela como um texto só; a barra é decorativa. */
export function Legenda({ titulo, de, ate, gradiente }: LegendaProps) {
  return (
    <div className="legenda" role="group" aria-label={`${titulo}: de ${de} a ${ate}`}>
      <span className="legenda__rotulo" aria-hidden="true">
        {de}
      </span>
      <span className="legenda__barra" aria-hidden="true" style={{ background: gradiente }} />
      <span className="legenda__rotulo" aria-hidden="true">
        {ate}
      </span>
    </div>
  );
}
