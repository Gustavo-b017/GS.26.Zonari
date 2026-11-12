import { useEffect, useState } from 'react';
import { ApiError } from '../../shared/api-client';
import type { AvisoIA } from '../../shared/tipos';
import { Button, Spinner, Texto } from '../../design-system';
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
    <section aria-label="Aviso da comunidade" className="aviso-ia">
      <h3>Resumo por IA</h3>
      {estado.status === 'carregando' && (
        <Texto>
          <Spinner rotulo="Gerando resumo" /> Gerando resumo da área… pode levar alguns segundos.
        </Texto>
      )}
      {estado.status === 'erro' && (
        <>
          <Texto icone="info">Resumo por IA indisponível agora.</Texto>
          {!estado.semRetry && (
            <Button variant="ghost" onClick={() => setTentativa((n) => n + 1)}>
              Tentar de novo
            </Button>
          )}
        </>
      )}
      {estado.status === 'ok' && estado.dados.estado === 'sem_dados' && (
        <Texto icone="info">Ainda não há informações suficientes para um resumo desta área.</Texto>
      )}
      {estado.status === 'ok' && estado.dados.estado === 'indisponivel' && (
        <Texto icone="info">Resumo em revisão ou indisponível no momento.</Texto>
      )}
      {estado.status === 'ok' && estado.dados.estado === 'publicado' && estado.dados.aviso && (
        <>
          <p>{estado.dados.aviso.resumo}</p>
          {estado.dados.aviso.recomendacoes.length > 0 && (
            <ul>
              {estado.dados.aviso.recomendacoes.map((r) => (
                <li key={r}>{r}</li>
              ))}
            </ul>
          )}
          <Texto icone="info">Gerado por IA com base nos relatos e BOs. Pode conter imprecisões.</Texto>
        </>
      )}
    </section>
  );
}
