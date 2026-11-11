import { useState, type FormEvent } from 'react';
import { Alert, BottomSheet, Button, Card, Field, Input, Lista, Nota, ScreenHeader, Secao, Spinner, Texto } from '../../design-system';
import { ApiError } from '../../shared/api-client';
import type { Membro } from '../../shared/tipos';
import { CompartilharLocalizacao } from './CompartilharLocalizacao';
import { ConviteSheet } from './ConviteSheet';
import { MembroItem } from './MembroItem';
import { useCirculo } from './useCirculo';

const irParaCasa = () => {
  window.location.hash = 'casa';
};

function mensagemEntrar(err: unknown): string {
  if (err instanceof ApiError && err.status === 404) return 'Código inválido ou expirado. Peça um novo código.';
  if (err instanceof ApiError && err.status === 409) return 'Você já faz parte desse círculo ou este é o seu próprio código.';
  return err instanceof ApiError ? err.message : 'Não foi possível entrar. Tente de novo.';
}

export function CirculoScreen() {
  const { estado, semCasa, recarregar, gerarConvite, entrar, remover } = useCirculo();
  const [convidando, setConvidando] = useState(false);
  const [digitando, setDigitando] = useState(false);
  const [codigo, setCodigo] = useState('');
  const [enviandoCodigo, setEnviandoCodigo] = useState(false);
  const [erroEntrar, setErroEntrar] = useState<string | null>(null);
  const [entrou, setEntrou] = useState(false);
  const [paraRemover, setParaRemover] = useState<Membro | null>(null);
  const [removendo, setRemovendo] = useState(false);
  const [erroRemover, setErroRemover] = useState<string | null>(null);

  function abrirCodigo() {
    setErroEntrar(null);
    setEntrou(false);
    setDigitando(true);
  }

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
        alinhar="esquerda"
        titulo="Meu círculo"
        apoio="Quem você ama vê só o nível de atenção da sua região."
      />

      {semCasa && (
        <Nota
          acao={
            <Button variant="ghost" onClick={irParaCasa}>
              Cadastrar casa
            </Button>
          }
        >
          Seus membros ainda não veem o nível da sua região.
        </Nota>
      )}

      <Card titulo="Convide quem você ama">
        <p>Gere um código e envie para quem você quer no seu círculo.</p>
        <Button block onClick={() => setConvidando(true)}>
          Gerar código de convite
        </Button>
        <Button variant="ghost" block onClick={abrirCodigo}>
          Tenho um código
        </Button>
      </Card>

      {estado.status === 'carregando' && <Spinner rotulo="Carregando seu círculo" />}

      {estado.status === 'erro' && (
        <>
          <Alert tom="erro">Não foi possível carregar o círculo.</Alert>
          <Button variant="secondary" block onClick={() => void recarregar()}>
            Tentar de novo
          </Button>
        </>
      )}

      {estado.status === 'ok' && (
        <Secao titulo="Membros" contagem={estado.membros.length}>
          {estado.membros.length === 0 ? (
            <Texto>Ninguém no círculo ainda.</Texto>
          ) : (
            <Card>
              <Lista>
                {estado.membros.map((membro) => (
                  <MembroItem key={membro.usuario_id} membro={membro} onRemover={abrirRemocao} />
                ))}
              </Lista>
            </Card>
          )}
        </Secao>
      )}

      {estado.status === 'ok' && <CompartilharLocalizacao membros={estado.membros} />}

      <Texto icone="cadeado">Só quem você escolher vê sua localização, e só enquanto você compartilha. Nada do seu trajeto fica salvo.</Texto>

      <BottomSheet aberto={digitando} titulo="Entrar em um círculo" onFechar={() => setDigitando(false)}>
        <form className="formulario" onSubmit={enviarCodigo} noValidate>
          <Field
            id="codigo-convite"
            label="Código de convite"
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
          <Button type="submit" block loading={enviandoCodigo}>
            Entrar no círculo
          </Button>
        </form>
      </BottomSheet>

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
