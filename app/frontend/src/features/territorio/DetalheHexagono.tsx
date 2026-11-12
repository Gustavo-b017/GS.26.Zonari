import { Alert, Button, EmptyState, Estatistica, NivelDestaque, Secao, Spinner, Texto } from '../../design-system';
import { AvisoHexagono } from '../ia/AvisoHexagono';
import { ListaPontos } from '../atencao/ListaPontos';
import { rotuloNivel } from './cor';
import { useDetalhe } from './useHexagonos';

const CATEGORIA = [
  ['furto', 'Furto'],
  ['roubo', 'Roubo'],
  ['contra_pessoa', 'Contra a pessoa'],
  ['outros', 'Outros'],
] as const;

/** Conteúdo do BottomSheet: nível, aviso da IA, números e pontos de um hexágono (res 9) tocado no mapa. */
export function DetalheHexagono({ h3, onMudou }: { h3: string; onMudou?: () => void }) {
  const [carga, recarregar] = useDetalhe(h3);

  if (carga.status === 'carregando')
    return (
      <EmptyState icone="mapa" titulo="Carregando…" acao={<Spinner rotulo="Carregando detalhes da área" />} />
    );

  if (carga.status === 'erro')
    return (
      <div className="detalhe">
        <Alert tom="erro">{carga.mensagem}</Alert>
        <Button onClick={recarregar}>Tentar de novo</Button>
      </div>
    );

  const d = carga.dados;
  if (!d.estimado && d.score === 0 && d.bos_12m === 0 && d.pontos.length === 0)
    return (
      <EmptyState
        icone="check"
        titulo="Sem registros recentes aqui"
        texto={d.bairro ? `Nenhum registro nos últimos 12 meses em ${d.bairro}.` : 'Nenhum registro nos últimos 12 meses.'}
      />
    );

  return (
    <div className="detalhe">
      <NivelDestaque tom={d.nivel} rotulo={rotuloNivel(d.nivel)} local={d.bairro}>
        {d.estimado && 'Estimado pelas áreas vizinhas: não há registros neste ponto, mas há em pelo menos 3 hexágonos ao redor.'}
      </NivelDestaque>
      <AvisoHexagono h3={h3} />
      {!d.estimado && (
        <Secao titulo="Registros no último ano" nivel={3}>
          <div className="estatisticas estatisticas--2">
            <Estatistica largo valor={d.bos_12m} rotulo="boletins de ocorrência" />
            {CATEGORIA.map(([chave, rotulo]) => (
              <Estatistica key={chave} valor={d.bos_por_categoria[chave]} rotulo={rotulo} />
            ))}
          </div>
        </Secao>
      )}
      <Secao titulo="Pontos de atenção" contagem={d.pontos.length} nivel={3}>
        {d.pontos.length === 0 ? (
          <Texto icone="info">Nenhum ponto de atenção relatado aqui.</Texto>
        ) : (
          <ListaPontos pontos={d.pontos} onMudou={onMudou} />
        )}
      </Secao>
    </div>
  );
}
