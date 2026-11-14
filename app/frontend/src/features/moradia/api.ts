import { ApiError, requisitar } from '../../shared/api-client';
import type { Casa, Endereco, RespostaOcrCasa } from '../../shared/tipos';

export const ocrCasa = (imagem: File) => {
  const formulario = new FormData();
  formulario.append('imagem', imagem);
  return requisitar<RespostaOcrCasa>('POST', '/casa/ocr', { formulario });
};

export type OrigemConfirmacao = 'ocr_confirmado' | 'ocr_corrigido' | 'digitado';

export const confirmarCasa = (endereco: Endereco, origem: OrigemConfirmacao) =>
  requisitar<Casa>('POST', '/casa/confirmar', { corpo: { endereco, origem } });

export const casaManual = (lat: number, lng: number) =>
  requisitar<Casa>('POST', '/casa/manual', { corpo: { lat, lng } });

/** Retorna null quando o morador ainda não cadastrou a casa (404). */
export async function obterCasa(): Promise<Casa | null> {
  try {
    return await requisitar<Casa>('GET', '/casa');
  } catch (err) {
    if (err instanceof ApiError && err.status === 404) return null;
    throw err;
  }
}

export const excluirCasa = () => requisitar<void>('DELETE', '/casa');
