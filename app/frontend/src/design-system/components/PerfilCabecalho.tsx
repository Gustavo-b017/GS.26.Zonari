import type { ReactNode } from 'react';
import { Avatar } from './Avatar';

/** Cabeçalho do perfil em linha: avatar grande à esquerda; nome (h1), e-mail e selo opcional ao lado. */
export function PerfilCabecalho({ nome, email, children }: { nome: string; email: string; children?: ReactNode }) {
  return (
    <header className="perfil-cab">
      <Avatar nome={nome} grande />
      <div className="perfil-cab__texto">
        <h1 className="perfil-cab__nome">{nome}</h1>
        <p className="perfil-cab__email">{email}</p>
        {children}
      </div>
    </header>
  );
}
