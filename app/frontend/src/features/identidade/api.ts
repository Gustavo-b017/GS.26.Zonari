import { requisitar } from '../../shared/api-client';
import type { Resumo, Sessao, Usuario } from '../../shared/tipos';

export const registrar = (nome: string, email: string, senha: string) =>
  requisitar<Sessao>('POST', '/auth/registrar', { corpo: { nome, email, senha } });

export const login = (email: string, senha: string) =>
  requisitar<Sessao>('POST', '/auth/login', { corpo: { email, senha } });

export const me = () => requisitar<Usuario>('GET', '/me');

export const obterResumo = () => requisitar<Resumo>('GET', '/me/resumo');
