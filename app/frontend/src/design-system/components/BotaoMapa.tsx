import { Icon, type NomeIcone } from '../primitives/Icon';

interface BotaoMapaProps {
  icone: NomeIcone;
  /** Vira aria-label e title (o botão só tem ícone). */
  rotulo: string;
  onClick: () => void;
  /** Controle ligado (ex.: camada visível): borda e ícone na cor de marca. */
  ativo?: boolean;
}

/** Botão quadrado flutuante no canto superior direito do palco do mapa. */
export function BotaoMapa({ icone, rotulo, onClick, ativo = false }: BotaoMapaProps) {
  return (
    <button
      type="button"
      className={ativo ? 'botao-mapa botao-mapa--ativo' : 'botao-mapa'}
      aria-label={rotulo}
      title={rotulo}
      aria-haspopup="dialog"
      aria-expanded={ativo}
      onClick={onClick}
    >
      <Icon nome={icone} />
    </button>
  );
}
