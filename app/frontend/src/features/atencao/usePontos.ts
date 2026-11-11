import { useEffect, useState } from 'react';
import type { Map as MapaGl } from 'maplibre-gl';
import type { Ponto } from '../../shared/tipos';
import { listarPontos } from './api';

const ESPERA_MS = 300;

/** Pontos na área visível: busca por bbox em `moveend` (debounce) e cancela a requisição anterior. `versao` força recarga. */
export function usePontos(mapa: MapaGl, versao: number) {
  const [pontos, setPontos] = useState<Ponto[]>([]);
  const [erro, setErro] = useState<string | null>(null);

  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>;
    let ctrl: AbortController | null = null;

    function buscar() {
      ctrl?.abort();
      const atual = new AbortController();
      ctrl = atual;
      const b = mapa.getBounds();
      listarPontos([b.getWest(), b.getSouth(), b.getEast(), b.getNorth()], atual.signal).then(
        (lista) => {
          setPontos(lista);
          setErro(null);
        },
        (e: unknown) => {
          if (!atual.signal.aborted) setErro(e instanceof Error ? e.message : 'Falha ao carregar os pontos.');
        },
      );
    }

    const agendar = () => {
      clearTimeout(timer);
      timer = setTimeout(buscar, ESPERA_MS);
    };
    mapa.on('moveend', agendar);
    buscar();
    return () => {
      mapa.off('moveend', agendar);
      clearTimeout(timer);
      ctrl?.abort();
    };
  }, [mapa, versao]);

  return { pontos, erro };
}
