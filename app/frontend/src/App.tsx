import { lazy, Suspense, useEffect, useState, type ComponentType } from 'react';
import { Spinner, TabBar, type NomeIcone } from './design-system';
import { useSessao } from './shared/sessao';
import { EntrarScreen } from './features/identidade/EntrarScreen';
import { ChatBot } from './features/ia/ChatBot';
import { EnvioPosicao } from './features/localizacao/EnvioPosicao';

const lazyTela = (carregar: () => Promise<Record<string, unknown>>, nome: string) =>
  lazy(() => carregar().then((m) => ({ default: m[nome] as ComponentType<any> })));
const PerfilScreen = lazyTela(() => import('./features/identidade/PerfilScreen'), 'PerfilScreen');
const MapaScreen = lazyTela(() => import('./features/territorio/MapaScreen'), 'MapaScreen');
const CirculoScreen = lazyTela(() => import('./features/circulo/CirculoScreen'), 'CirculoScreen');
const CadastroCasaScreen = lazyTela(() => import('./features/moradia/CadastroCasaScreen'), 'CadastroCasaScreen');

const Carregando = () => (
  <div className="carregando">
    <Spinner rotulo="Carregando" />
  </div>
);

type Aba = 'mapa' | 'circulo' | 'perfil';

const ABAS: { id: Aba; rotulo: string; icone: NomeIcone; Tela: ComponentType }[] = [
  { id: 'mapa', rotulo: 'Mapa', icone: 'mapa', Tela: MapaScreen },
  { id: 'circulo', rotulo: 'Círculo', icone: 'circulo', Tela: CirculoScreen },
  { id: 'perfil', rotulo: 'Perfil', icone: 'perfil', Tela: PerfilScreen },
];

function abaDoHash(): Aba {
  const h = window.location.hash.slice(1);
  return ABAS.some((a) => a.id === h) ? (h as Aba) : 'mapa';
}

const irPara = (rota: string) => {
  window.location.hash = rota;
};

export function App() {
  const { usuario, carregando } = useSessao();
  const [aba, setAba] = useState<Aba>(abaDoHash);
  const [emCasa, setEmCasa] = useState(() => window.location.hash === '#casa');

  useEffect(() => {
    const ouvir = () => {
      setAba(abaDoHash());
      setEmCasa(window.location.hash === '#casa');
    };
    window.addEventListener('hashchange', ouvir);
    return () => window.removeEventListener('hashchange', ouvir);
  }, []);

  if (carregando) {
    return (
      <div className="carregando">
        <Spinner rotulo="Carregando" />
        <p>Carregando…</p>
      </div>
    );
  }

  if (!usuario) return <EntrarScreen />;

  if (emCasa) {
    return (
      <div className="shell">
        <div className="palco">
        <div className="conteudo">
          <Suspense fallback={<Carregando />}>
          <CadastroCasaScreen
            atualizando={usuario.tem_casa}
            aoConcluir={() => {
              irPara('perfil');
            }}
            aoVoltar={() => irPara('perfil')}
          />
          </Suspense>
        </div>
        <ChatBot />
        </div>
        <EnvioPosicao />
      </div>
    );
  }

  const atual = ABAS.find((a) => a.id === aba) ?? ABAS[0];
  const Tela = atual.Tela;
  return (
    <div className="shell">
      <div className="palco">
        <div className="conteudo">
          <Suspense fallback={<Carregando />}>
            <Tela />
          </Suspense>
        </div>
        <ChatBot />
      </div>
      <EnvioPosicao />
      <TabBar
        atual={aba}
        itens={ABAS.map((a) => ({ id: a.id, rotulo: a.rotulo, icone: a.icone, href: `#${a.id}` }))}
      />
    </div>
  );
}
