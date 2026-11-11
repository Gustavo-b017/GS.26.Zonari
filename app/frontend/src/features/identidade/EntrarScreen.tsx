import { useState, type FormEvent } from 'react';
import { Alert, Button, Card, Field, Input, ScreenHeader } from '../../design-system';
import { ApiError } from '../../shared/api-client';
import { useSessao } from '../../shared/sessao';

const SENHA_MINIMA = 8;

export function EntrarScreen() {
  const { entrar, registrar } = useSessao();
  const [criando, setCriando] = useState(false);
  const [nome, setNome] = useState('');
  const [email, setEmail] = useState('');
  const [senha, setSenha] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);

  function validar(): string | null {
    if (criando && !nome.trim()) return 'Informe seu nome.';
    if (!email.trim()) return 'Informe seu e-mail.';
    if (!senha) return 'Informe sua senha.';
    if (criando && senha.length < SENHA_MINIMA) return `A senha precisa ter pelo menos ${SENHA_MINIMA} caracteres.`;
    return null;
  }

  async function enviar(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const problema = validar();
    if (problema) {
      setErro(problema);
      return;
    }
    setErro(null);
    setEnviando(true);
    try {
      if (criando) await registrar(nome.trim(), email.trim(), senha);
      else await entrar(email.trim(), senha);
      // Sucesso: o App troca esta tela pelo shell; nada a fazer aqui.
    } catch (err) {
      if (err instanceof ApiError && err.status === 401 && !criando) {
        setErro('E-mail ou senha incorretos.');
      } else {
        setErro(err instanceof ApiError ? err.message : 'Não foi possível entrar. Tente de novo.');
      }
      setEnviando(false);
    }
  }

  function alternarModo() {
    setCriando(!criando);
    setErro(null);
  }

  return (
    <main className="entrada">
      <ScreenHeader titulo={criando ? 'Criar conta' : 'Entrar'} apoio="Zonari: cuidar de quem é seu." />
      <Card>
        <form className="formulario" onSubmit={enviar} noValidate>
          {criando && (
            <Field id="nome" label="Nome">
              <Input
                autoComplete="name"
                value={nome}
                disabled={enviando}
                onChange={(e) => setNome(e.target.value)}
              />
            </Field>
          )}
          <Field id="email" label="E-mail">
            <Input
              type="email"
              inputMode="email"
              autoComplete="email"
              value={email}
              disabled={enviando}
              onChange={(e) => setEmail(e.target.value)}
            />
          </Field>
          <Field id="senha" label="Senha" ajuda={criando ? `Mínimo de ${SENHA_MINIMA} caracteres.` : undefined}>
            <Input
              type="password"
              autoComplete={criando ? 'new-password' : 'current-password'}
              value={senha}
              disabled={enviando}
              onChange={(e) => setSenha(e.target.value)}
            />
          </Field>
          {erro && <Alert tom="erro">{erro}</Alert>}
          <Button type="submit" block loading={enviando}>
            {enviando ? (criando ? 'Criando conta…' : 'Entrando…') : criando ? 'Criar conta' : 'Entrar'}
          </Button>
        </form>
      </Card>
      <Button variant="ghost" block onClick={alternarModo} disabled={enviando}>
        {criando ? 'Já tenho conta. Entrar' : 'Não tenho conta. Criar conta'}
      </Button>
    </main>
  );
}
