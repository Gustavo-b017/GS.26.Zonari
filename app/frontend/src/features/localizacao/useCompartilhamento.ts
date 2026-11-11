import { useSyncExternalStore } from 'react';
import { ApiError } from '../../shared/api-client';
import { definirCompartilhamento, obterCompartilhamento } from './api';

// Store de módulo: App (envio de posição) e tela do Círculo veem o mesmo estado.
interface Estado {
  membroIds: number[] | null;
  erro: string | null;
}

let estado: Estado = { membroIds: null, erro: null };
const ouvintes = new Set<() => void>();
// Respostas em voo de uma sessão anterior não podem gravar no estado da seguinte.
let geracao = 0;

function mudar(novo: Partial<Estado>) {
  estado = { ...estado, ...novo };
  ouvintes.forEach((f) => f());
}

const assinar = (f: () => void) => {
  ouvintes.add(f);
  return () => void ouvintes.delete(f);
};
const ler = () => estado;

const mensagem = (e: unknown) => (e instanceof ApiError ? e.message : 'Algo deu errado. Tente de novo.');

/** Volta ao estado inicial (ao sair da sessão) e descarta respostas em voo. */
export function zerarCompartilhamento() {
  geracao++;
  mudar({ membroIds: null, erro: null });
}

async function recarregar(): Promise<void> {
  const g = geracao;
  try {
    const r = await obterCompartilhamento();
    if (g === geracao) mudar({ membroIds: r.membro_ids, erro: null });
  } catch (e) {
    if (g === geracao) mudar({ erro: mensagem(e) });
  }
}

/** Lança ApiError em falha; o estado só muda no sucesso. */
async function definir(ids: number[]): Promise<void> {
  const g = geracao;
  const r = await definirCompartilhamento(ids);
  if (g === geracao) mudar({ membroIds: r.membro_ids, erro: null });
}

export function useCompartilhamento() {
  const { membroIds, erro } = useSyncExternalStore(assinar, ler);
  return { membroIds, erro, definir, recarregar };
}
