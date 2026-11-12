import { Fragment } from 'react';
import { Alert, Badge, Button, EmptyState, Spinner, Texto } from '../../design-system';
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

/** Conteúdo do BottomSheet: o que sabemos de um hexágono (res 9) tocado no mapa. */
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
      <Badge tom={d.nivel}>{rotuloNivel(d.nivel)}</Badge>
      {d.estimado && (
        <Texto icone="info">
          Estimado pelas áreas vizinhas: não há registros neste ponto, mas há em pelo menos 3 hexágonos ao redor.
        </Texto>
      )}
      <dl className="dados">
        {d.bairro && (
          <>
            <dt>Bairro</dt>
            <dd>{d.bairro}</dd>
          </>
        )}
        {!d.estimado && (
          <>
            <dt>BOs no último ano</dt>
            <dd>{d.bos_12m}</dd>
            {CATEGORIA.map(([chave, rotulo]) => (
              <Fragment key={chave}>
                <dt>{rotulo}</dt>
                <dd>{d.bos_por_categoria[chave]}</dd>
              </Fragment>
            ))}
          </>
        )}
      </dl>
      <AvisoHexagono h3={h3} />
      <section aria-label="Pontos de atenção">
        <h3>Pontos de atenção</h3>
        {d.pontos.length === 0 ? (
          <p>Nenhum ponto de atenção relatado aqui.</p>
        ) : (
          <ListaPontos pontos={d.pontos} onMudou={onMudou} />
        )}
      </section>
    </div>
  );
}
