import { Icon, type NomeIcone } from '../primitives/Icon';

interface OpcaoCartaoProps {
  icone: NomeIcone;
  titulo: string;
  descricao: string;
  /** Opção comum: botão. */
  onClick?: () => void;
  /** Opção de foto: o cartão vira o rótulo de um input de arquivo (câmera/galeria). */
  onEscolherArquivo?: (arquivo: File) => void;
  id?: string;
}

/** Cartão grande de escolha (ícone + título + descrição), alvo de toque >= 44px. */
export function OpcaoCartao({ icone, titulo, descricao, onClick, onEscolherArquivo, id }: OpcaoCartaoProps) {
  const corpo = (
    <>
      <span className="opcao__icone">
        <Icon nome={icone} />
      </span>
      <span className="opcao__texto">
        <span className="opcao__titulo">{titulo}</span>
        <span className="opcao__descricao">{descricao}</span>
      </span>
    </>
  );
  if (!onEscolherArquivo) {
    return (
      <button type="button" className="opcao" onClick={onClick}>
        {corpo}
      </button>
    );
  }
  return (
    <div className="opcao-arquivo">
      <input
        id={id}
        className="sr-only"
        type="file"
        accept="image/*"
        capture="environment"
        onChange={(e) => {
          const arquivo = e.target.files?.[0];
          e.target.value = '';
          if (arquivo) onEscolherArquivo(arquivo);
        }}
      />
      <label htmlFor={id} className="opcao">
        {corpo}
      </label>
    </div>
  );
}
