import { requisitar } from '../../shared/api-client';
import type { HexagonoDetalhe, HexagonoResumo } from '../../shared/tipos';

export const listarHexagonos = () => requisitar<HexagonoResumo[]>('GET', '/hexagonos');

export const detalheHexagono = (h3: string) =>
  requisitar<HexagonoDetalhe>('GET', `/hexagonos/${encodeURIComponent(h3)}`);
