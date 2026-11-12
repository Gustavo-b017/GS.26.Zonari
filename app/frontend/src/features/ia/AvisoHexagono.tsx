import { useEffect, useState } from 'react';
import { ApiError } from '../../shared/api-client';
import type { AvisoIA } from '../../shared/tipos';
import { Button, ListaPassos, Secao, Spinner, Texto } from '../../design-system';
import { obterAviso } from './api';

type Estado = { status: 'carregando' } | { status: 'ok'; dados: AvisoIA } | { status: 'erro'; semRetry: boolean };

/** Aviso gerado por IA para o hexágono aberto. Qualquer falha vira estado neutro; nunca mostra erro cru. */
export function AvisoHexagono({ h3 }: { h3: string }) {
  const [estado, setEstado] = useState<Estado>({ status: 'carregando' });
  const [tentativa, setTentativa] = useState(0);

  useEffect(() => {
    const ctl = new AbortController();
    setEstado({ status: 'carregando' });
    obterAviso(h3, ctl.signal).then(
      (dados) => setEstado({ status: 'ok', dados }),
      (err: unknown) => {
        if (ctl.signal.aborted) return;
        setEstado({ status: 'erro', semRetry: err instanceof ApiError && err.status === 503 });
      },
    );
    return () => ctl.abort();
  }, [h3, tentativa]);

  return (
    <Secao titulo="Resumo por IA" nivel={3}>
      <div className="aviso">
        {estado.status === 'carregando' && (
          <div className="aviso__estado">
            <Texto>
              <Spinner rotulo="Gerando resumo" /> Gerando resumo da área… pode levar alguns segundos.
            </Texto>
          </div>
        )}
        {estado.status === 'erro' && (
          <div className="aviso__estado">
            <Texto icone="info">Resumo por IA indisponível agora.</Texto>
            {!estado.semRetry && (
              <Button variant="ghost" onClick={() => setTentativa((n) => n + 1)}>
                Tentar de novo
              </Button>
            )}
          </div>
        )}
        {estado.status === 'ok' && estado.dados.estado === 'sem_dados' && (
          <div className="aviso__estado">
            <Texto icone="info">Ainda não há informações suficientes para um resumo desta área.</Texto>
          </div>
        )}
        {estado.status === 'ok' && estado.dados.estado === 'indisponivel' && (
          <div className="aviso__estado">
            <Texto icone="info">Resumo em revisão ou indisponível no momento.</Texto>
          </div>
        )}
        {estado.status === 'ok' && estado.dados.estado === 'publicado' && estado.dados.aviso && (
          <>
            <p className="aviso__resumo">{estado.dados.aviso.resumo}</p>
            {estado.dados.aviso.recomendacoes.length > 0 && (
              <>
                <h4 className="aviso__sub">O que você pode fazer</h4>
                <ListaPassos itens={estado.dados.aviso.recomendacoes} />
              </>
            )}
            <Texto icone="info">Gerado por IA com base nos relatos e BOs. Pode conter imprecisões.</Texto>
          </>
        )}
      </div>
    </Secao>
  );
}
