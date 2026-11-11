import { ChipGroup, Icon, Interruptor, Pictograma } from '../../design-system';
import { ROTULO_TIPO } from '../atencao/api';
import type { TipoPonto } from '../../shared/tipos';
import type { Base } from './CamadaBase';

export interface Camadas {
  base: Base;
  calor: boolean;
  hexagonos: boolean;
  pontos: boolean;
  membros: boolean;
  tipo: TipoPonto | null;
}

export const CAMADAS_PADRAO: Camadas = { base: 'mapa', calor: true, hexagonos: false, pontos: true, membros: true, tipo: null };

const CHAVE = 'zonari.camadas';
const TIPOS = Object.keys(ROTULO_TIPO) as TipoPonto[];

/** Lê as camadas salvas, validando cada campo; sem storage ou JSON inválido cai no padrão. */
export function lerCamadas(): Camadas {
  try {
    const j = JSON.parse(localStorage.getItem(CHAVE) ?? 'null') as Partial<Record<keyof Camadas, unknown>> | null;
    if (!j || typeof j !== 'object') return CAMADAS_PADRAO;
    const bool = (k: 'calor' | 'hexagonos' | 'pontos' | 'membros') => (typeof j[k] === 'boolean' ? j[k] : CAMADAS_PADRAO[k]);
    return {
      base: j.base === 'satelite' ? 'satelite' : 'mapa',
      calor: bool('calor'),
      hexagonos: bool('hexagonos'),
      pontos: bool('pontos'),
      membros: bool('membros'),
      tipo: TIPOS.find((t) => t === j.tipo) ?? null,
    };
  } catch {
    return CAMADAS_PADRAO;
  }
}

export function salvarCamadas(c: Camadas) {
  try {
    localStorage.setItem(CHAVE, JSON.stringify(c));
  } catch {
    /* sem storage: fica em memória */
  }
}

type FiltroTipo = TipoPonto | 'todos';

const BASES = [
  { valor: 'mapa' as Base, rotulo: 'Mapa', icone: <Icon nome="mapa" /> },
  { valor: 'satelite' as Base, rotulo: 'Satélite', icone: <Icon nome="pin" /> },
];
const TIPOS_OPCOES = [
  { valor: 'todos' as FiltroTipo, rotulo: 'Todos', icone: <Icon nome="pin" /> },
  ...TIPOS.map((valor) => ({ valor: valor as FiltroTipo, rotulo: ROTULO_TIPO[valor], icone: <Pictograma nome={valor} /> })),
];

interface PainelCamadasProps {
  camadas: Camadas;
  onMudar: (c: Camadas) => void;
}

/** Conteúdo do sheet "Camadas do mapa": base, liga/desliga das camadas e filtro por tipo de ponto. */
export function PainelCamadas({ camadas, onMudar }: PainelCamadasProps) {
  const set = (parte: Partial<Camadas>) => onMudar({ ...camadas, ...parte });
  return (
    <>
      <ChipGroup legenda="Mapa base" opcoes={BASES} valor={camadas.base} onChange={(base) => set({ base })} />
      <Interruptor rotulo="Mapa de calor" ligado={camadas.calor} onMudar={(calor) => set({ calor })} />
      <Interruptor
        rotulo="Mostrar hexágonos"
        descricao="Toque em um para ver as informações"
        ligado={camadas.hexagonos}
        onMudar={(hexagonos) => set({ hexagonos })}
      />
      <Interruptor rotulo="Pontos de atenção" ligado={camadas.pontos} onMudar={(pontos) => set({ pontos })} />
      <Interruptor rotulo="Membros do círculo" ligado={camadas.membros} onMudar={(membros) => set({ membros })} />
      {camadas.pontos && (
        <ChipGroup
          legenda="Tipo de ponto"
          opcoes={TIPOS_OPCOES}
          valor={camadas.tipo ?? 'todos'}
          onChange={(v) => set({ tipo: v === 'todos' ? null : v })}
        />
      )}
    </>
  );
}
