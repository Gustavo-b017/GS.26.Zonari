import { cloneElement, type InputHTMLAttributes, type ReactElement } from 'react';

export function Input(props: InputHTMLAttributes<HTMLInputElement>) {
  return <input className="input" {...props} />;
}

interface ControleAcessivel {
  id?: string;
  'aria-describedby'?: string;
  'aria-invalid'?: boolean;
}

interface FieldProps {
  id: string;
  label: string;
  ajuda?: string;
  erro?: string | null;
  children: ReactElement<ControleAcessivel>;
}

/** Rótulo + controle + ajuda + erro. Liga o controle com id, aria-describedby e aria-invalid. */
export function Field({ id, label, ajuda, erro, children }: FieldProps) {
  const descritores = [ajuda && `${id}-ajuda`, erro && `${id}-erro`].filter(Boolean).join(' ') || undefined;
  return (
    <div className="campo">
      <label className="campo__rotulo" htmlFor={id}>
        {label}
      </label>
      {cloneElement(children, {
        id,
        'aria-describedby': descritores,
        'aria-invalid': erro ? true : undefined,
      })}
      {ajuda && (
        <p id={`${id}-ajuda`} className="campo__ajuda">
          {ajuda}
        </p>
      )}
      {erro && (
        <p id={`${id}-erro`} className="campo__erro">
          {erro}
        </p>
      )}
    </div>
  );
}
