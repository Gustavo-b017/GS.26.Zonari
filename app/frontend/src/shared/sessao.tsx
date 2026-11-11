import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';
import { aoExpirarSessao, getToken, setToken } from './api-client';
import { login, me, registrar } from '../features/identidade/api';
import type { Sessao, Usuario } from './tipos';

interface SessaoContexto {
  usuario: Usuario | null;
  carregando: boolean;
  entrar: (email: string, senha: string) => Promise<void>;
  registrar: (nome: string, email: string, senha: string) => Promise<void>;
  sair: () => void;
}

const Contexto = createContext<SessaoContexto | null>(null);

export function SessaoProvider({ children }: { children: ReactNode }) {
  const [usuario, setUsuario] = useState<Usuario | null>(null);
  const [carregando, setCarregando] = useState(() => getToken() !== null);

  const encerrar = useCallback(() => {
    setToken(null);
    setUsuario(null);
  }, []);

  const guardar = useCallback((sessao: Sessao) => {
    setToken(sessao.token);
    setUsuario(sessao.usuario);
  }, []);

  useEffect(() => {
    aoExpirarSessao(encerrar);
  }, [encerrar]);

  // Restaura a sessão a partir do token guardado.
  useEffect(() => {
    if (getToken() === null) return;
    let ativo = true;
    me()
      .then((u) => ativo && setUsuario(u))
      .catch(() => ativo && encerrar())
      .finally(() => ativo && setCarregando(false));
    return () => {
      ativo = false;
    };
  }, [encerrar]);

  const valor = useMemo<SessaoContexto>(
    () => ({
      usuario,
      carregando,
      entrar: async (email, senha) => guardar(await login(email, senha)),
      registrar: async (nome, email, senha) => guardar(await registrar(nome, email, senha)),
      sair: encerrar,
    }),
    [usuario, carregando, guardar, encerrar],
  );

  return <Contexto.Provider value={valor}>{children}</Contexto.Provider>;
}

export function useSessao(): SessaoContexto {
  const ctx = useContext(Contexto);
  if (!ctx) throw new Error('useSessao precisa estar dentro de SessaoProvider');
  return ctx;
}
