import { useState } from 'react';
import { Alert, BottomSheet, Button, Card, Interruptor, Secao, Texto } from '../../design-system';
import { ApiError } from '../../shared/api-client';
import type { Membro } from '../../shared/tipos';
import { useCompartilhamento } from '../localizacao/useCompartilhamento';

export function CompartilharLocalizacao({ membros }: { membros: Membro[] }) {
  const { membroIds, definir, recarregar } = useCompartilhamento();
  const [gravando, setGravando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const [pendente, setPendente] = useState<number[] | null>(null);

  if (membros.length === 0) return null;

  const ids = membroIds ?? [];
  const todos = membros.every((m) => ids.includes(m.usuario_id));

  async function gravar(novos: number[]) {
    setGravando(true);
    setErro(null);
    try {
      await definir(novos);
    } catch (err) {
      if (err instanceof ApiError && err.status === 422) {
        setErro('Esse membro não está mais no seu círculo.');
        await recarregar();
      } else {
        setErro(err instanceof ApiError ? err.message : 'Não foi possível salvar. Tente de novo.');
      }
    } finally {
      setGravando(false);
    }
  }

  function mudar(novos: number[]) {
    // Primeiro compartilhamento (lista estava vazia) exige consentimento explícito.
    if (ids.length === 0 && novos.length > 0) setPendente(novos);
    else void gravar(novos);
  }

  function alternarMembro(id: number, ligado: boolean) {
    mudar(ligado ? [...ids, id] : ids.filter((i) => i !== id));
  }

  function confirmar() {
    const novos = pendente;
    setPendente(null);
    if (novos) void gravar(novos);
  }

  const desabilitado = gravando || membroIds === null;

  return (
    <Secao titulo="Compartilhar minha localização">
      <Card>
        <div className="formulario">
          <Interruptor
            rotulo="Todo o círculo"
            ligado={todos}
            desabilitado={desabilitado}
            onMudar={(ligado) => mudar(ligado ? membros.map((m) => m.usuario_id) : [])}
          />
          {membros.map((m) => {
            const ligado = ids.includes(m.usuario_id);
            return (
              <Interruptor
                key={m.usuario_id}
                rotulo={m.nome}
                descricao={ligado ? 'Vê sua localização' : 'Não vê'}
                ligado={ligado}
                desabilitado={desabilitado}
                onMudar={(l) => alternarMembro(m.usuario_id, l)}
              />
            );
          })}
          {erro && <Alert tom="erro">{erro}</Alert>}
        </div>
      </Card>
      <Texto>Quem entrar no círculo depois não vê sua localização até você ligar.</Texto>

      <BottomSheet aberto={pendente !== null} titulo="Compartilhar sua localização?" onFechar={() => setPendente(null)}>
        <div className="formulario">
          <p>
            Só a sua posição atual é compartilhada, enquanto o app estiver aberto, atualizada a cada 20 segundos. Quem vê:
            apenas os membros que você escolheu.
          </p>
          <p>Seu trajeto não é guardado, e a posição expira em 2 minutos. Você pode parar a qualquer momento.</p>
          <div className="acoes">
            <Button variant="secondary" onClick={() => setPendente(null)}>
              Agora não
            </Button>
            <Button onClick={confirmar}>Compartilhar</Button>
          </div>
        </div>
      </BottomSheet>
    </Secao>
  );
}
