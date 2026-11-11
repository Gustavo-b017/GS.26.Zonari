import type { ReactNode } from 'react';
import { Avatar } from './Avatar';

/** Cabeçalho do perfil: avatar grande, nome (h1), e-mail e um selo opcional. */
export function PerfilCabecalho({ nome, email, children }: { nome: string; email: string; children?: ReactNode }) {
  return (
    <header className="perfil-cab">
      <Avatar nome={nome} grande />
      <h1 className="perfil-cab__nome">{nome}</h1>
      <p className="perfil-cab__email">{email}</p>
      {children}
    </header>
  );
}
