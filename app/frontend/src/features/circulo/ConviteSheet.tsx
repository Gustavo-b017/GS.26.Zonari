import { useEffect, useState } from 'react';
import { Alert, BottomSheet, Button, CodigoConvite, Spinner } from '../../design-system';
import { ApiError } from '../../shared/api-client';
import type { Convite } from '../../shared/tipos';

type Estado = { status: 'carregando' } | { status: 'erro'; mensagem: string } | { status: 'ok'; convite: Convite };

interface ConviteSheetProps {
  aberto: boolean;
  onFechar: () => void;
  gerar: () => Promise<Convite>;
}

/** Gera um código novo a cada abertura. */
export function ConviteSheet({ aberto, onFechar, gerar }: ConviteSheetProps) {
  const [estado, setEstado] = useState<Estado>({ status: 'carregando' });
  const [tentativa, setTentativa] = useState(0);

  useEffect(() => {
    if (!aberto) return;
    let ativo = true;
    setEstado({ status: 'carregando' });
    gerar()
      .then((convite) => ativo && setEstado({ status: 'ok', convite }))
      .catch(
        (err) =>
          ativo &&
          setEstado({
            status: 'erro',
            mensagem: err instanceof ApiError ? err.message : 'Não foi possível gerar o código. Tente de novo.',
          }),
      );
    return () => {
      ativo = false;
    };
    // gerar muda a cada render: o código só é gerado ao abrir ou em "Tentar de novo"
  }, [aberto, tentativa]);

  return (
    <BottomSheet aberto={aberto} titulo="Convidar para o círculo" onFechar={onFechar}>
      <div className="formulario">
        <p>Envie este código para quem você quer no seu círculo. Ele vale por 48 horas.</p>
        {estado.status === 'carregando' && <Spinner rotulo="Gerando código" />}
        {estado.status === 'erro' && (
          <>
            <Alert tom="erro">{estado.mensagem}</Alert>
            <Button variant="secondary" block onClick={() => setTentativa((t) => t + 1)}>
              Tentar de novo
            </Button>
          </>
        )}
        {estado.status === 'ok' && (
          <CodigoConvite
            codigo={estado.convite.codigo}
            validade={`Válido até ${new Date(estado.convite.expira_em).toLocaleString('pt-BR', {
              day: '2-digit',
              month: '2-digit',
              hour: '2-digit',
              minute: '2-digit',
            })}.`}
          />
        )}
      </div>
    </BottomSheet>
  );
}
