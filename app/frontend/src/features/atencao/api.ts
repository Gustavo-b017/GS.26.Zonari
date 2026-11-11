import { requisitar } from '../../shared/api-client';
import type { Gravidade, NovoPonto, Ponto, TipoPonto } from '../../shared/tipos';

export const ROTULO_TIPO: Record<TipoPonto, string> = {
  luz_apagada: 'Luz apagada',
  rua_deserta: 'Rua deserta',
  calcada_ruim: 'Calçada ruim',
  outro: 'Outro',
};

export const ROTULO_GRAVIDADE: Record<Gravidade, string> = { baixa: 'baixa', media: 'média', alta: 'alta' };

/** bbox = [minLng, minLat, maxLng, maxLat]. `sinal` cancela a requisição. */
export const listarPontos = (bbox: [number, number, number, number], sinal?: AbortSignal) =>
  requisitar<Ponto[]>('GET', `/pontos?bbox=${bbox.join(',')}`, { sinal });

export const criarPonto = (novo: NovoPonto) => requisitar<Ponto>('POST', '/pontos', { corpo: novo });

export const confirmarPonto = (id: number) => requisitar<Ponto>('POST', `/pontos/${id}/confirmar`);

export const ocultarPonto = (id: number) => requisitar<Ponto>('POST', `/pontos/${id}/ocultar`);
