import { useEffect, useState } from 'react';
import { Alert, Badge, Button, Card, Estatistica, PerfilCabecalho, Secao, Spinner, Texto } from '../../design-system';
import { useSessao } from '../../shared/sessao';
import type { Casa, Resumo } from '../../shared/tipos';
import { obterCasa } from '../moradia/api';
import { rotuloNivel } from '../territorio/cor';
import { obterResumo } from './api';
import { ExclusaoDados } from './ExclusaoDados';

const ORIGEM: Record<string, string> = {
  manual: 'Marcada no mapa',
  ocr_confirmado: 'Pelo comprovante',
  ocr_corrigido: 'Pelo comprovante',
  digitado: 'Endereço digitado',
};

type Carga<T> = { status: 'carregando' } | { status: 'erro' } | { status: 'ok'; dado: T };

const ir = (aba: string) => () => {
  window.location.hash = aba;
};

function useCarga<T>(buscar: () => Promise<T>): Carga<T> {
  const [estado, setEstado] = useState<Carga<T>>({ status: 'carregando' });
  useEffect(() => {
    let ativo = true;
    buscar()
      .then((dado) => ativo && setEstado({ status: 'ok', dado }))
      .catch(() => ativo && setEstado({ status: 'erro' }));
    return () => {
      ativo = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return estado;
}

function MinhaCasa({ estado }: { estado: Carga<Casa | null> }) {
  if (estado.status === 'carregando') return <Spinner rotulo="Verificando sua casa" />;
  if (estado.status === 'erro') return <Alert tom="atencao">Não foi possível verificar agora. Tente de novo mais tarde.</Alert>;
  const casa = estado.dado;
  if (casa === null) {
    return (
      <>
        <p>Cadastre sua casa para ver a atenção da sua região e compartilhar com o seu círculo.</p>
        <Button block onClick={ir('casa')}>
          Cadastrar minha casa
        </Button>
      </>
    );
  }
  return (
    <>
      <div className="perfil-casa">
        <Badge tom={casa.nivel}>{rotuloNivel(casa.nivel)}</Badge>
        <Texto>{ORIGEM[casa.origem] ?? 'Casa cadastrada'}</Texto>
      </div>
      <p>Nível de atenção da região da sua casa, atualizado com BOs e relatos confirmados.</p>
      <div className="perfil-casa__acoes">
        <Button block onClick={ir('mapa')}>
          Ver no mapa
        </Button>
        <Button variant="ghost" block onClick={ir('casa')}>
          Atualizar casa
        </Button>
      </div>
    </>
  );
}

function Participacao({ estado }: { estado: Carga<Resumo> }) {
  if (estado.status === 'carregando') return <Spinner rotulo="Carregando sua participação" />;
  if (estado.status === 'erro') return <Texto icone="info">Não foi possível carregar sua participação agora.</Texto>;
  const { relatos, confirmacoes, membros_circulo } = estado.dado;
  return (
    <div className="estatisticas">
      <Estatistica valor={relatos} rotulo="Relatos feitos" />
      <Estatistica valor={confirmacoes} rotulo="Confirmações dadas" />
      <Estatistica valor={membros_circulo} rotulo="Pessoas no círculo" />
    </div>
  );
}

export function PerfilScreen() {
  const { usuario, sair } = useSessao();
  const casaCarregada = useCarga(obterCasa);
  const [casaExcluida, setCasaExcluida] = useState(false);
  const casa: Carga<Casa | null> = casaExcluida ? { status: 'ok', dado: null } : casaCarregada;
  const resumo = useCarga(obterResumo);

  if (!usuario) return null;

  return (
    <main className="tela">
      <PerfilCabecalho nome={usuario.nome} email={usuario.email}>
        {usuario.papel === 'operador' && <Badge>Operador · modera pontos</Badge>}
      </PerfilCabecalho>

      <Secao titulo="Minha participação">
        <Participacao estado={resumo} />
        <Texto>Cada relato confirmado ajuda a sua região a ficar mais segura.</Texto>
      </Secao>

      <Card titulo="Minha casa">
        <MinhaCasa estado={casa} />
      </Card>

      <Secao titulo="Privacidade">
        <Card>
          <ul className="lista-icones">
            <li>
              <Texto icone="cadeado">Sua localização só é compartilhada se você ligar, com quem você escolher</Texto>
            </li>
            <li>
              <Texto icone="circulo">Seu círculo vê apenas o nível de atenção</Texto>
            </li>
            <li>
              <Texto icone="camera">A foto do comprovante é lida e descartada</Texto>
            </li>
          </ul>
        </Card>
      </Secao>

      <ExclusaoDados temCasa={casa.status === 'ok' && casa.dado !== null} aoExcluirCasa={() => setCasaExcluida(true)} />
      <Button variant="ghost" block onClick={sair}>
        Sair
      </Button>
      <p className="rodape">Zonari · cuidar de quem é seu</p>
    </main>
  );
}
