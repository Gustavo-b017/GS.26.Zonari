import type { TextareaHTMLAttributes } from 'react';

/** Campo de texto multilinha; use dentro de `Field`. */
export function Textarea(props: TextareaHTMLAttributes<HTMLTextAreaElement>) {
  return <textarea className="input input--area" rows={3} {...props} />;
}
