import { useId, type ReactNode } from 'react';

export interface OpcaoChip<T extends string> {
  valor: T;
  rotulo: string;
  icone: ReactNode;
}

interface ChipGroupProps<T extends string> {
  legenda: string;
  opcoes: OpcaoChip<T>[];
  valor: T | null;
  onChange: (v: T) => void;
  erro?: string | null;
}

/** Escolha única com chips grandes (ícone + texto). Radios nativos: setas navegam, leitor de tela anuncia o grupo. */
export function ChipGroup<T extends string>({ legenda, opcoes, valor, onChange, erro }: ChipGroupProps<T>) {
  const nome = useId();
  return (
    <fieldset className="chips">
      <legend className="campo__rotulo">{legenda}</legend>
      <div className="chips__grade">
        {opcoes.map((o) => (
          <label key={o.valor} className="chip">
            <input
              className="chip__radio sr-only"
              type="radio"
              name={nome}
              value={o.valor}
              checked={valor === o.valor}
              onChange={() => onChange(o.valor)}
            />
            <span className="chip__corpo">
              {o.icone}
              {o.rotulo}
            </span>
          </label>
        ))}
      </div>
      {erro && <p className="campo__erro">{erro}</p>}
    </fieldset>
  );
}
