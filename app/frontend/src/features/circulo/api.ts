import { requisitar } from '../../shared/api-client';
import type { Convite, Membro } from '../../shared/tipos';

export const gerarConvite = () => requisitar<Convite>('POST', '/circulo/convite');

export const entrarCirculo = (codigo: string) =>
  requisitar<Membro>('POST', '/circulo/entrar', { corpo: { codigo } });

export const listarCirculo = () => requisitar<Membro[]>('GET', '/circulo');

export const removerMembro = (usuarioId: number) =>
  requisitar<void>('DELETE', `/circulo/${usuarioId}`);
