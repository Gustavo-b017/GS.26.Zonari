import { useState } from 'react';
import { Button } from '../primitives/Button';
import { Alert, type TomAlerta } from './Alert';

interface CodigoConviteProps {
  codigo: string;
  validade: string;
}

/** Código grande, validade e ações de copiar e compartilhar (compartilhar só se o navegador tiver navigator.share). */
export function CodigoConvite({ codigo, validade }: CodigoConviteProps) {
  const [aviso, setAviso] = useState<{ tom: TomAlerta; texto: string } | null>(null);
  const podeCompartilhar = typeof navigator.share === 'function';

  async function copiar() {
    try {
      await navigator.clipboard.writeText(codigo);
      setAviso({ tom: 'info', texto: 'Código copiado.' });
    } catch {
      setAviso({ tom: 'atencao', texto: 'Não foi possível copiar. Anote o código acima.' });
    }
  }

  async function compartilhar() {
    try {
      await navigator.share({ title: 'Zonari', text: `Entre no meu círculo de proteção no Zonari com o código ${codigo}.` });
    } catch (err) {
      if (err instanceof DOMException && err.name === 'AbortError') return;
      setAviso({ tom: 'atencao', texto: 'Não foi possível compartilhar. Copie o código.' });
    }
  }

  return (
    <div className="codigo">
      <p className="codigo__valor">{codigo}</p>
      <p className="codigo__validade">{validade}</p>
      <div className="acoes">
        <Button variant="secondary" onClick={copiar}>
          Copiar código
        </Button>
        {podeCompartilhar && <Button onClick={compartilhar}>Compartilhar</Button>}
      </div>
      {aviso && <Alert tom={aviso.tom}>{aviso.texto}</Alert>}
    </div>
  );
}
