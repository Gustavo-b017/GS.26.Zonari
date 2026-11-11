import { useEffect, useRef, useState } from 'react';
import { Button, Nota } from '../../design-system';
import { ApiError } from '../../shared/api-client';
import { enviarPosicao } from './api';
import { useCompartilhamento, zerarCompartilhamento } from './useCompartilhamento';

const INTERVALO_MS = 20_000;

/** Envia a posição enquanto houver compartilhamento ligado e mostra o indicador fixo. */
export function EnvioPosicao() {
  const { membroIds, definir, recarregar } = useCompartilhamento();
  const [negada, setNegada] = useState(false);
  const [erroParar, setErroParar] = useState(false);
  const total = membroIds?.length ?? 0;
  const ligado = total > 0;
  const ultimoEnvio = useRef(0);

  useEffect(() => {
    void recarregar();
  }, [recarregar]);

  // Desmontar = sair da sessão (App troca a árvore): não deixa membroIds do usuário anterior.
  useEffect(() => () => zerarCompartilhamento(), []);

  useEffect(() => {
    if (!ligado) return;
    if (!navigator.geolocation) {
      setNegada(true);
      return;
    }
    ultimoEnvio.current = 0;
    const id = navigator.geolocation.watchPosition(
      (pos) => {
        setNegada(false);
        const agora = Date.now();
        if (agora - ultimoEnvio.current < INTERVALO_MS) return;
        ultimoEnvio.current = agora;
        enviarPosicao(pos.coords.latitude, pos.coords.longitude).catch((e: unknown) => {
          if (e instanceof ApiError && e.status === 409) void recarregar();
        });
      },
      (err) => err.code === err.PERMISSION_DENIED && setNegada(true),
      { enableHighAccuracy: true },
    );
    return () => navigator.geolocation.clearWatch(id);
  }, [ligado, recarregar]);

  if (!ligado) return null;

  const parar = () => {
    setErroParar(false);
    definir([]).catch(() => setErroParar(true));
  };

  return (
    <div className="envio-posicao">
      <Nota
        acao={
          <Button variant="ghost" onClick={parar}>
            Parar
          </Button>
        }
      >
        {negada
          ? 'Sem permissão de localização: ninguém está vendo sua posição.'
          : `Compartilhando sua localização com ${total} ${total === 1 ? 'pessoa' : 'pessoas'}`}
        {erroParar && ' Não foi possível parar. Tente de novo.'}
      </Nota>
    </div>
  );
}
