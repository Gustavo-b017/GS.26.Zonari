import { useState, type FormEvent } from 'react';
import { Alert, BottomSheet, Button, Field, Input } from '../../design-system';
import { ApiError } from '../../shared/api-client';
import { useSessao } from '../../shared/sessao';
import { excluirCasa } from '../moradia/api';
import { excluirConta } from './api';

type Dialogo = 'casa' | 'conta' | null;

const mensagem = (e: unknown) => (e instanceof ApiError ? e.message : 'Algo deu errado. Tente de novo.');

/** Ações de privacidade do Perfil (LGPD): excluir a casa e excluir a conta, ambas com confirmação. */
export function ExclusaoDados({ temCasa, aoExcluirCasa }: { temCasa: boolean; aoExcluirCasa: () => void }) {
  const { sair } = useSessao();
  const [dialogo, setDialogo] = useState<Dialogo>(null);
  const [senha, setSenha] = useState('');
  const [erro, setErro] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);

  const fechar = () => {
    if (enviando) return;
    setDialogo(null);
    setSenha('');
    setErro(null);
  };

  async function executar(acao: () => Promise<void>, depois: () => void) {
    setEnviando(true);
    setErro(null);
    try {
      await acao();
      setEnviando(false);
      setDialogo(null);
      setSenha('');
      depois();
    } catch (e) {
      setErro(mensagem(e));
      setEnviando(false);
    }
  }

  const confirmarCasa = () => executar(excluirCasa, aoExcluirCasa);
  const confirmarConta = (e: FormEvent) => {
    e.preventDefault();
    return executar(() => excluirConta(senha), sair); // sair limpa a sessão: volta à tela de entrada
  };

  return (
    <>
      {temCasa && (
        <Button variant="ghost" block onClick={() => setDialogo('casa')}>
          Excluir casa
        </Button>
      )}
      <Button variant="danger" block onClick={() => setDialogo('conta')}>
        Excluir minha conta
      </Button>

      <BottomSheet aberto={dialogo === 'casa'} titulo="Excluir casa" onFechar={fechar}>
        <p>Apagamos a localização da sua casa. Sua conta, seus relatos e o seu círculo continuam.</p>
        {erro && <Alert tom="atencao">{erro}</Alert>}
        <Button variant="danger" block loading={enviando} onClick={confirmarCasa}>
          Excluir casa
        </Button>
        <Button variant="ghost" block onClick={fechar}>
          Cancelar
        </Button>
      </BottomSheet>

      <BottomSheet aberto={dialogo === 'conta'} titulo="Excluir minha conta" onFechar={fechar}>
        <form onSubmit={confirmarConta}>
          <p>
            Apagamos seu cadastro, sua casa e seus vínculos do círculo. Seus relatos e confirmações continuam no mapa, sem
            o seu nome. Não dá para desfazer.
          </p>
          <Field id="senha-exclusao" label="Confirme sua senha" erro={erro}>
            <Input type="password" autoComplete="current-password" value={senha} onChange={(e) => setSenha(e.target.value)} />
          </Field>
          <Button type="submit" variant="danger" block loading={enviando} disabled={senha === ''}>
            Excluir minha conta
          </Button>
          <Button variant="ghost" block onClick={fechar}>
            Cancelar
          </Button>
        </form>
      </BottomSheet>
    </>
  );
}
