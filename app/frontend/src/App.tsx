import { useEffect, useState, type FC } from 'react';
import { Spinner, TabBar, type NomeIcone } from './design-system';
import { useSessao } from './shared/sessao';
import { EntrarScreen } from './features/identidade/EntrarScreen';
import { PerfilScreen } from './features/identidade/PerfilScreen';
import { MapaScreen } from './features/territorio/MapaScreen';
import { CirculoScreen } from './features/circulo/CirculoScreen';
import { CadastroCasaScreen } from './features/moradia/CadastroCasaScreen';
import { ChatBot } from './features/ia/ChatBot';
import { EnvioPosicao } from './features/localizacao/EnvioPosicao';

type Aba = 'mapa' | 'circulo' | 'perfil';

const ABAS: { id: Aba; rotulo: string; icone: NomeIcone; Tela: FC }[] = [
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
          <CadastroCasaScreen
            atualizando={usuario.tem_casa}
            aoConcluir={() => {
              irPara('perfil');
            }}
            aoVoltar={() => irPara('perfil')}
          />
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
          <Tela />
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
