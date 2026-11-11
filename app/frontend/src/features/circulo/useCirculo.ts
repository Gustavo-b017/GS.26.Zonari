import { useCallback, useEffect, useState } from 'react';
import type { Membro } from '../../shared/tipos';
import { entrarCirculo, gerarConvite, listarCirculo, removerMembro } from './api';

export type EstadoCirculo = { status: 'carregando' } | { status: 'erro' } | { status: 'ok'; membros: Membro[] };

/** Lista do círculo. Toda ação recarrega a lista depois, mesmo se falhar (ex.: 409 mostra o estado real). */
export function useCirculo() {
  const [estado, setEstado] = useState<EstadoCirculo>({ status: 'carregando' });

  const recarregar = useCallback(async () => {
    try {
      const membros = await listarCirculo();
      setEstado({ status: 'ok', membros });
    } catch {
      setEstado((atual) => (atual.status === 'ok' ? atual : { status: 'erro' }));
    }
  }, []);

  useEffect(() => {
    void recarregar();
  }, [recarregar]);

  async function acao<T>(fazer: () => Promise<T>): Promise<T> {
    try {
      return await fazer();
    } finally {
      await recarregar();
    }
  }

  return {
    estado,
    recarregar,
    gerarConvite: () => acao(gerarConvite),
    entrar: (codigo: string) => acao(() => entrarCirculo(codigo)),
    remover: (usuarioId: number) => acao(() => removerMembro(usuarioId)),
  };
}
