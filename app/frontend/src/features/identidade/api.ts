import { requisitar } from '../../shared/api-client';
import type { Resumo, Sessao, Usuario } from '../../shared/tipos';

export const registrar = (nome: string, email: string, senha: string) =>
  requisitar<Sessao>('POST', '/auth/registrar', { corpo: { nome, email, senha } });

export const login = (email: string, senha: string) =>
  requisitar<Sessao>('POST', '/auth/login', { corpo: { email, senha } });

export const me = () => requisitar<Usuario>('GET', '/me');

export const obterResumo = () => requisitar<Resumo>('GET', '/me/resumo');

/** Exclusão LGPD: exige a senha no corpo; pontos e confirmações ficam anonimizados no servidor. */
export const excluirConta = (senha: string) => requisitar<void>('DELETE', '/me', { corpo: { senha } });
