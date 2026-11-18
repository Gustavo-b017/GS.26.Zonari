import { useEffect, useId, useRef, type ReactNode } from 'react';
import { createPortal } from 'react-dom';
import { IconButton } from '../primitives/Button';

const FOCAVEIS =
  'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

interface BottomSheetProps {
  aberto: boolean;
  titulo: string;
  onFechar: () => void;
  children: ReactNode;
}

/** Diálogo modal inferior: foco preso dentro, Esc fecha, foco volta ao gatilho. */
export function BottomSheet({ aberto, titulo, onFechar, children }: BottomSheetProps) {
  const painel = useRef<HTMLDivElement>(null);
  const fecharRef = useRef(onFechar);
  fecharRef.current = onFechar;
  const idTitulo = useId();

  useEffect(() => {
    if (!aberto) return;
    const anterior = document.activeElement as HTMLElement | null;
    const el = painel.current;
    const focaveis = () => Array.from(el?.querySelectorAll<HTMLElement>(FOCAVEIS) ?? []);
    (focaveis()[0] ?? el)?.focus();

    function teclar(e: KeyboardEvent) {
      if (e.key === 'Escape') {
        e.preventDefault();
        fecharRef.current();
        return;
      }
      if (e.key !== 'Tab') return;
      const lista = focaveis();
      if (lista.length === 0) {
        e.preventDefault();
        return;
      }
      const primeiro = lista[0];
      const ultimo = lista[lista.length - 1];
      if (e.shiftKey && document.activeElement === primeiro) {
        e.preventDefault();
        ultimo.focus();
      } else if (!e.shiftKey && document.activeElement === ultimo) {
        e.preventDefault();
        primeiro.focus();
      }
    }

    document.addEventListener('keydown', teclar);
    return () => {
      document.removeEventListener('keydown', teclar);
      anterior?.focus();
    };
  }, [aberto]);

  if (!aberto) return null;

  // Portal no body: fora do stacking context do ponto de montagem (ex.: .mapa__sobre z 3), o z 50 vale e cobre o FAB.
  return createPortal(
    <div
      className="sheet-fundo"
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) fecharRef.current();
      }}
    >
      <div ref={painel} role="dialog" aria-modal="true" aria-labelledby={idTitulo} tabIndex={-1} className="sheet">
        <div className="sheet__alca" aria-hidden="true" />
        <header className="sheet__cabecalho">
          <h2 id={idTitulo}>{titulo}</h2>
          <IconButton icone="x" rotulo="Fechar" onClick={onFechar} />
        </header>
        <div className="sheet__corpo">{children}</div>
      </div>
    </div>,
    document.body,
  );
}
