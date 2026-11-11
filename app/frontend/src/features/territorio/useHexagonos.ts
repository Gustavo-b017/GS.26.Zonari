import { useCallback, useEffect, useState } from 'react';
import type { Casa, HexagonoDetalhe, HexagonoResumo } from '../../shared/tipos';
import { obterCasa } from '../moradia/api';
import { detalheHexagono, listarHexagonos } from './api';

export type Carga<T> = { status: 'carregando' } | { status: 'erro'; mensagem: string } | { status: 'ok'; dados: T; erro?: string };

const mensagemDe = (err: unknown) => (err instanceof Error ? err.message : 'Sem conexão. Verifique a internet.');

/**
 * Carrega `buscar()` ao montar e a cada `recarregar()`; ignora respostas de chamadas antigas.
 * `manter`: no refetch conserva os dados anteriores; falha vira `erro` em `ok`, sem apagá-los.
 */
function useCarga<T>(buscar: (() => Promise<T>) | null, manter = false) {
  const [carga, setCarga] = useState<Carga<T>>({ status: 'carregando' });
  const [tentativa, setTentativa] = useState(0);

  useEffect(() => {
    if (!buscar) return;
    let vivo = true;
    setCarga((c) => (manter && c.status === 'ok' ? { status: 'ok', dados: c.dados } : { status: 'carregando' }));
    buscar().then(
      (dados) => vivo && setCarga({ status: 'ok', dados }),
      (err) =>
        vivo &&
        setCarga((c) =>
          manter && c.status === 'ok' ? { ...c, erro: mensagemDe(err) } : { status: 'erro', mensagem: mensagemDe(err) },
        ),
    );
    return () => {
      vivo = false;
    };
  }, [buscar, tentativa, manter]);

  return [carga, useCallback(() => setTentativa((n) => n + 1), [])] as const;
}

const buscarMapa = async (): Promise<{ hexagonos: HexagonoResumo[]; casa: Casa | null }> => {
  // a casa é opcional: falha dela não derruba o mapa
  const [hexagonos, casa] = await Promise.all([listarHexagonos(), obterCasa().catch(() => null)]);
  return { hexagonos, casa };
};

/** Hexágonos com score > 0 e a casa do morador (para centralizar). Refetch mantém os dados anteriores. */
export const useHexagonos = () => useCarga(buscarMapa, true);

/** Detalhe de um hexágono; `h3` null = nada selecionado. */
export function useDetalhe(h3: string | null) {
  const buscar = useCallback(() => detalheHexagono(h3 as string), [h3]);
  return useCarga<HexagonoDetalhe>(h3 ? buscar : null);
}
