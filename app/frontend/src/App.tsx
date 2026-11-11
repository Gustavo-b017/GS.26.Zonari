import { useEffect, useState, type FC } from 'react';
import { Alert, Button, Spinner, TabBar, type NomeIcone } from './design-system';
import { useSessao } from './shared/sessao';
import { EntrarScreen } from './features/identidade/EntrarScreen';
import { PerfilScreen } from './features/identidade/PerfilScreen';
import { MapaScreen } from './features/territorio/MapaScreen';
import { CirculoScreen } from './features/circulo/CirculoScreen';
import { CadastroCasaScreen } from './features/moradia/CadastroCasaScreen';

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
  const [casaFeita, setCasaFeita] = useState(false);
  const [conviteFechado, setConviteFechado] = useState(false);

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
        <div className="conteudo">
          <CadastroCasaScreen
            atualizando={usuario.tem_casa}
            aoConcluir={() => {
              setCasaFeita(true);
              irPara('perfil');
            }}
            aoVoltar={() => irPara('perfil')}
          />
        </div>
      </div>
    );
  }

  const atual = ABAS.find((a) => a.id === aba) ?? ABAS[0];
  const Tela = atual.Tela;
  // Convite só fora do mapa: empurraria o mapa para baixo.
  const convidar = aba !== 'mapa' && !usuario.tem_casa && !casaFeita && !conviteFechado;

  return (
    <div className="shell">
      <div className="conteudo">
        {convidar && (
          <div className="tela">
            <Alert tom="info">
              Cadastre sua casa para ver o nível de atenção do seu entorno. Só você vê a localização.
            </Alert>
            <Button block onClick={() => irPara('casa')}>
              Cadastrar minha casa
            </Button>
            <Button variant="ghost" block onClick={() => setConviteFechado(true)}>
              Agora não
            </Button>
          </div>
        )}
        <Tela />
      </div>
      <TabBar
        atual={aba}
        itens={ABAS.map((a) => ({ id: a.id, rotulo: a.rotulo, icone: a.icone, href: `#${a.id}` }))}
      />
    </div>
  );
}
