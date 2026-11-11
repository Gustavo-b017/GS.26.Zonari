import { requisitar } from '../../shared/api-client';

export interface PosicaoMembro {
  usuario_id: number;
  nome: string;
  lat: number;
  lng: number;
  atualizada_em: string;
}

export const obterCompartilhamento = () =>
  requisitar<{ membro_ids: number[] }>('GET', '/localizacao/compartilhamento');

export const definirCompartilhamento = (membro_ids: number[]) =>
  requisitar<{ membro_ids: number[] }>('PUT', '/localizacao/compartilhamento', { corpo: { membro_ids } });

export const enviarPosicao = (lat: number, lng: number) =>
  requisitar<void>('PUT', '/localizacao/posicao', { corpo: { lat, lng } });

export const posicoesDoCirculo = () => requisitar<PosicaoMembro[]>('GET', '/localizacao/membros');
