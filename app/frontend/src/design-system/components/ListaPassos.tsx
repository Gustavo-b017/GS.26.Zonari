import { Icon } from '../primitives/Icon';

/** Lista de recomendações com marca de check por item. */
export function ListaPassos({ itens }: { itens: string[] }) {
  return (
    <ul className="passos">
      {itens.map((t) => (
        <li key={t}>
          <Icon nome="check" />
          <span>{t}</span>
        </li>
      ))}
    </ul>
  );
}
