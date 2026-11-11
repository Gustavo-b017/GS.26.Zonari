export type NomePictograma = 'luz_apagada' | 'rua_deserta' | 'calcada_ruim' | 'outro';

/** Traços (atributo `d`) numa grade 24x24. Fonte única: o SVG e o desenho em canvas do mapa usam o mesmo dado. */
export const TRACOS_PICTOGRAMA: Record<NomePictograma, string[]> = {
  luz_apagada: [
    'M9 18h6M10 21h4',
    'M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2V16h5v-.1c0-.8.4-1.5 1-2A6 6 0 0 0 12 3Z',
    'M4 4l16 16',
  ],
  rua_deserta: ['M8 3 5 21M16 3l3 18', 'M12 5v3M12 11v3M12 17v3'],
  calcada_ruim: ['M4 4h16v16H4Z', 'M4 12l5 2 3-4 3 4 5-2'],
  outro: ['M6 12h.01M12 12h.01M18 12h.01'],
};

/** Pictograma de tipo de ponto de atenção (decorativo: o texto acompanha). */
export function Pictograma({ nome }: { nome: NomePictograma }) {
  return (
    <svg className="icone" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
      {TRACOS_PICTOGRAMA[nome].map((d) => (
        <path key={d} d={d} />
      ))}
    </svg>
  );
}
