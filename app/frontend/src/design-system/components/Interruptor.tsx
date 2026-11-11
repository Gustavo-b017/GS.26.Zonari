import { useId } from 'react';

interface InterruptorProps {
  ligado: boolean;
  onMudar: (ligado: boolean) => void;
  rotulo: string;
  descricao?: string;
  desabilitado?: boolean;
}

/** Linha com rótulo (+ descrição) e switch liga/desliga; a linha inteira é o botão (alvo >= 44px). */
export function Interruptor({ ligado, onMudar, rotulo, descricao, desabilitado }: InterruptorProps) {
  const id = useId();
  return (
    <button
      type="button"
      role="switch"
      aria-checked={ligado}
      aria-labelledby={`${id}-r`}
      aria-describedby={descricao ? `${id}-d` : undefined}
      disabled={desabilitado}
      className="interruptor"
      onClick={() => onMudar(!ligado)}
    >
      <span className="interruptor__texto">
        <span id={`${id}-r`} className="interruptor__rotulo">
          {rotulo}
        </span>
        {descricao && (
          <span id={`${id}-d`} className="interruptor__descricao">
            {descricao}
          </span>
        )}
      </span>
      <span className="interruptor__trilho" aria-hidden="true">
        <span className="interruptor__botao" />
      </span>
    </button>
  );
}
