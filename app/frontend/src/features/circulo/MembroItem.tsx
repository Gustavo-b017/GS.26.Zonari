import { Avatar, Badge, IconButton, ListItem } from '../../design-system';
import type { Membro, Nivel } from '../../shared/tipos';

const NIVEL: Record<Nivel, string> = {
  baixo: 'Atenção baixa',
  moderado: 'Atenção moderada',
  elevado: 'Atenção elevada',
};

export function MembroItem({ membro, onRemover }: { membro: Membro; onRemover: (membro: Membro) => void }) {
  const apoio = membro.nivel_casa ? (
    <Badge tom={membro.nivel_casa}>{NIVEL[membro.nivel_casa]}</Badge>
  ) : (
    'Ainda não cadastrou a casa'
  );

  return (
    <ListItem
      avatar={<Avatar nome={membro.nome} />}
      titulo={membro.nome}
      apoio={apoio}
      acao={<IconButton icone="x" rotulo={`Remover ${membro.nome}`} onClick={() => onRemover(membro)} />}
    />
  );
}
