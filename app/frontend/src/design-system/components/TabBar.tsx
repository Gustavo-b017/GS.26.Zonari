import { Icon, type NomeIcone } from '../primitives/Icon';

export interface AbaItem {
  id: string;
  rotulo: string;
  icone: NomeIcone;
  href: string;
}

export function TabBar({ itens, atual }: { itens: AbaItem[]; atual: string }) {
  return (
    <nav className="tabbar" aria-label="Principal">
      {itens.map((item) => (
        <a
          key={item.id}
          href={item.href}
          className="tabbar__item"
          aria-current={item.id === atual ? 'page' : undefined}
        >
          <Icon nome={item.icone} />
          <span>{item.rotulo}</span>
        </a>
      ))}
    </nav>
  );
}
