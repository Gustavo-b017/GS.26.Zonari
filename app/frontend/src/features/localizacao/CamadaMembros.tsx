import { useEffect } from 'react';
import { Marker, type Map as MapaGl } from 'maplibre-gl';
import { posicoesDoCirculo, type PosicaoMembro } from './api';

const INTERVALO_MS = 20_000;

function haQuanto(iso: string): string {
  const min = Math.max(0, Math.round((Date.now() - new Date(iso).getTime()) / 60_000));
  return min < 1 ? 'agora' : `há ${min} min`;
}

function criarElemento(p: PosicaoMembro): HTMLDivElement {
  const el = document.createElement('div');
  el.className = 'pin-membro';
  el.setAttribute('role', 'img');
  const bolinha = document.createElement('span');
  bolinha.className = 'pin-membro__bolinha';
  const rotulo = document.createElement('span');
  rotulo.className = 'pin-membro__rotulo';
  el.append(bolinha, rotulo);
  atualizarElemento(el, p);
  return el;
}

function atualizarElemento(el: HTMLElement, p: PosicaoMembro) {
  const primeiro = p.nome.trim().split(/\s+/)[0] ?? '';
  el.setAttribute('aria-label', `${p.nome}, atualizado ${haQuanto(p.atualizada_em)}`);
  (el.children[0] as HTMLElement).textContent = primeiro.charAt(0).toUpperCase();
  (el.children[1] as HTMLElement).textContent = primeiro;
}

/** Posição ao vivo dos membros do círculo que compartilham com o usuário: um marker por `usuario_id`, sem mover a câmera. */
export function CamadaMembros({ mapa }: { mapa: MapaGl }) {
  useEffect(() => {
    const markers = new Map<number, Marker>();
    let ativo = true;

    const buscar = async () => {
      if (document.hidden) return;
      try {
        const lista = await posicoesDoCirculo();
        if (!ativo) return;
        const vivos = new Set(lista.map((p) => p.usuario_id));
        for (const [id, m] of markers) {
          if (!vivos.has(id)) {
            m.remove();
            markers.delete(id);
          }
        }
        for (const p of lista) {
          const existente = markers.get(p.usuario_id);
          if (existente) {
            existente.setLngLat([p.lng, p.lat]);
            atualizarElemento(existente.getElement(), p);
          } else {
            markers.set(p.usuario_id, new Marker({ element: criarElemento(p), anchor: 'center' }).setLngLat([p.lng, p.lat]).addTo(mapa));
          }
        }
      } catch {
        // falha de rede: mantém os últimos e tenta no próximo ciclo
      }
    };

    void buscar();
    const timer = setInterval(() => void buscar(), INTERVALO_MS);
    const aoVoltar = () => !document.hidden && void buscar();
    document.addEventListener('visibilitychange', aoVoltar);
    return () => {
      ativo = false;
      clearInterval(timer);
      document.removeEventListener('visibilitychange', aoVoltar);
      markers.forEach((m) => m.remove());
      markers.clear();
    };
  }, [mapa]);

  return null;
}
