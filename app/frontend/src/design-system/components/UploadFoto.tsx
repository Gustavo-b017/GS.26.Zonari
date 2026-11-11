import { Icon } from '../primitives/Icon';

interface UploadFotoProps {
  id: string;
  rotulo: string;
  ajuda?: string;
  onEscolher: (arquivo: File) => void;
}

/** Escolher ou tirar foto. O input fica oculto; o rótulo vira o botão e recebe o foco visível. */
export function UploadFoto({ id, rotulo, ajuda, onEscolher }: UploadFotoProps) {
  return (
    <div className="upload">
      <input
        id={id}
        className="sr-only"
        type="file"
        accept="image/*"
        capture="environment"
        aria-describedby={ajuda ? `${id}-ajuda` : undefined}
        onChange={(e) => {
          const arquivo = e.target.files?.[0];
          e.target.value = ''; // permite escolher a mesma foto de novo
          if (arquivo) onEscolher(arquivo);
        }}
      />
      <label htmlFor={id} className="botao botao--primary botao--bloco upload__rotulo">
        <Icon nome="camera" />
        {rotulo}
      </label>
      {ajuda && (
        <p id={`${id}-ajuda`} className="campo__ajuda">
          {ajuda}
        </p>
      )}
    </div>
  );
}
