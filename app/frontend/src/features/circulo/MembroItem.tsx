import { Badge, Button, ListItem } from '../../design-system';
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
      titulo={membro.nome}
      apoio={apoio}
      acao={
        <Button variant="ghost" aria-label={`Remover ${membro.nome}`} onClick={() => onRemover(membro)}>
          Remover
        </Button>
      }
    />
  );
}
