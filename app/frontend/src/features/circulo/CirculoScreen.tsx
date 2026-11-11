import { useState, type FormEvent } from 'react';
import { Alert, BottomSheet, Button, Card, EmptyState, Field, Input, Lista, ScreenHeader, Spinner } from '../../design-system';
import { ApiError } from '../../shared/api-client';
import type { Membro } from '../../shared/tipos';
import { ConviteSheet } from './ConviteSheet';
import { MembroItem } from './MembroItem';
import { useCirculo } from './useCirculo';

function mensagemEntrar(err: unknown): string {
  if (err instanceof ApiError && err.status === 404) return 'Código inválido ou expirado. Peça um novo código.';
  if (err instanceof ApiError && err.status === 409) return 'Você já faz parte desse círculo ou este é o seu próprio código.';
  return err instanceof ApiError ? err.message : 'Não foi possível entrar. Tente de novo.';
}

export function CirculoScreen() {
  const { estado, recarregar, gerarConvite, entrar, remover } = useCirculo();
  const [convidando, setConvidando] = useState(false);
  const [codigo, setCodigo] = useState('');
  const [enviandoCodigo, setEnviandoCodigo] = useState(false);
  const [erroEntrar, setErroEntrar] = useState<string | null>(null);
  const [entrou, setEntrou] = useState(false);
  const [paraRemover, setParaRemover] = useState<Membro | null>(null);
  const [removendo, setRemovendo] = useState(false);
  const [erroRemover, setErroRemover] = useState<string | null>(null);

  async function enviarCodigo(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const valor = codigo.trim();
    if (!valor) {
      setErroEntrar('Digite o código.');
      return;
    }
    setErroEntrar(null);
    setEntrou(false);
    setEnviandoCodigo(true);
    try {
      await entrar(valor);
      setCodigo('');
      setEntrou(true);
    } catch (err) {
      setErroEntrar(mensagemEntrar(err));
    } finally {
      setEnviandoCodigo(false);
    }
  }

  function abrirRemocao(membro: Membro) {
    setErroRemover(null);
    setParaRemover(membro);
  }

  function fecharRemocao() {
    if (removendo) return;
    setParaRemover(null);
  }

  async function confirmarRemocao() {
    if (!paraRemover) return;
    setRemovendo(true);
    setErroRemover(null);
    try {
      await remover(paraRemover.usuario_id);
      setParaRemover(null);
    } catch (err) {
      setErroRemover(err instanceof ApiError ? err.message : 'Não foi possível remover. Tente de novo.');
    } finally {
      setRemovendo(false);
    }
  }

  return (
    <main className="tela">
      <ScreenHeader
        titulo="Meu círculo de proteção"
        apoio="Família e amigos veem só o nível de atenção da sua região, nunca onde você está."
      />

      {estado.status === 'carregando' && <Spinner rotulo="Carregando seu círculo" />}

      {estado.status === 'erro' && (
        <>
          <Alert tom="erro">Não foi possível carregar o círculo.</Alert>
          <Button variant="secondary" block onClick={() => void recarregar()}>
            Tentar de novo
          </Button>
        </>
      )}

      {estado.status === 'ok' && estado.membros.length === 0 && (
        <EmptyState
          icone="circulo"
          titulo="Seu círculo ainda está vazio"
          texto="Convide família e amigos para acompanhar a atenção da região de cada um."
          acao={<Button onClick={() => setConvidando(true)}>Convidar</Button>}
        />
      )}

      {estado.status === 'ok' && estado.membros.length > 0 && (
        <>
          <Button block onClick={() => setConvidando(true)}>
            Convidar
          </Button>
          <Card>
            <Lista>
              {estado.membros.map((membro) => (
                <MembroItem key={membro.usuario_id} membro={membro} onRemover={abrirRemocao} />
              ))}
            </Lista>
          </Card>
        </>
      )}

      <Card>
        <form className="formulario" onSubmit={enviarCodigo} noValidate>
          <Field
            id="codigo-convite"
            label="Tenho um código"
            ajuda="Use o código que alguém do círculo gerou para você."
            erro={erroEntrar}
          >
            <Input
              autoCapitalize="characters"
              autoCorrect="off"
              spellCheck={false}
              value={codigo}
              disabled={enviandoCodigo}
              onChange={(e) => setCodigo(e.target.value)}
            />
          </Field>
          {entrou && <Alert tom="info">Você entrou no círculo.</Alert>}
          <Button type="submit" variant="secondary" block loading={enviandoCodigo}>
            Entrar no círculo
          </Button>
        </form>
      </Card>

      <ConviteSheet aberto={convidando} onFechar={() => setConvidando(false)} gerar={gerarConvite} />

      <BottomSheet aberto={paraRemover !== null} titulo={`Remover ${paraRemover?.nome ?? ''}?`} onFechar={fecharRemocao}>
        <div className="formulario">
          <p>Vocês deixam de fazer parte do círculo um do outro.</p>
          {erroRemover && <Alert tom="erro">{erroRemover}</Alert>}
          <div className="acoes">
            <Button variant="secondary" onClick={fecharRemocao} disabled={removendo}>
              Cancelar
            </Button>
            <Button variant="danger" loading={removendo} onClick={() => void confirmarRemocao()}>
              Remover
            </Button>
          </div>
        </div>
      </BottomSheet>
    </main>
  );
}
