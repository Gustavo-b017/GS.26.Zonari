import { requisitar } from '../../shared/api-client';
import type { AvisoIA, RespostaChat } from '../../shared/tipos';

export const obterAviso = (h3: string, sinal?: AbortSignal) =>
  requisitar<AvisoIA>('GET', `/ia/avisos/${encodeURIComponent(h3)}`, { sinal });

export const perguntar = (pergunta: string, sinal?: AbortSignal) =>
  requisitar<RespostaChat>('POST', '/ia/chat', { corpo: { pergunta }, sinal });
