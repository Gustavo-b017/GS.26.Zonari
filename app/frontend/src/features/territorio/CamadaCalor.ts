import { cellToBoundary, cellToLatLng, cellToParent, getHexagonEdgeLengthAvg } from 'h3-js';
import type { GeoJSONSource, GeoJSONSourceSpecification, Map as MapaGl } from 'maplibre-gl';
import type { HexagonoResumo } from '../../shared/tipos';
import { abaixoDosPontos } from './CamadaBase';
import { corDoScore } from './cor';

const ID_CONTORNO = 'hex-contorno';
const OPACIDADE = 0.55;
const BLUR_POR_ARESTA = 0.5; // desvio do blur = metade da aresta do hexágono em px

interface Celula {
  cor: string;
  lat: number; // centro, para o culling antes de projetar
  lng: number;
  pts: [number, number][]; // [lng, lat]
}

/** Resolução desenhada por zoom (CONTRATO: >=13 res 9, 11-12 res 8, <11 res 7). */
export const resolucaoDoZoom = (zoom: number): number => (zoom >= 13 ? 9 : zoom >= 11 ? 8 : 7);

/** Agrega os hexágonos res 9 no pai da resolução `res`; score do grupo = máximo dos filhos. */
function agrupar(hexagonos: HexagonoResumo[], res: number): Celula[] {
  const maximo = new Map<string, number>();
  for (const h of hexagonos) {
    const id = res === 9 ? h.h3 : cellToParent(h.h3, res);
    maximo.set(id, Math.max(maximo.get(id) ?? 0, h.score));
  }
  return [...maximo].map(([id, score]) => {
    const [lat, lng] = cellToLatLng(id);
    return { cor: corDoScore(score), lat, lng, pts: cellToBoundary(id, true) as [number, number][] };
  });
}

const contornos = (celulas: Celula[]): GeoJSONSourceSpecification['data'] => ({
  type: 'FeatureCollection',
  features: celulas.map((c) => ({
    type: 'Feature',
    properties: {},
    geometry: { type: 'Polygon', coordinates: [[...c.pts, c.pts[0]]] },
  })),
});

function definirContornos(mapa: MapaGl, celulas: Celula[]): void {
  const dados = contornos(celulas);
  const fonte = mapa.getSource(ID_CONTORNO) as GeoJSONSource | undefined;
  if (fonte) {
    fonte.setData(dados);
    return;
  }
  mapa.addSource(ID_CONTORNO, { type: 'geojson', data: dados });
  // contorno quase invisível: linha escura a 6%, na mesma resolução do calor
  // abaixo do destaque (se já existe) e dos pins
  mapa.addLayer({ id: ID_CONTORNO, type: 'line', source: ID_CONTORNO, paint: {} }, mapa.getLayer('hex-destaque') ? 'hex-destaque' : abaixoDosPontos(mapa));
  aplicarContorno(mapa);
}

// estado do contorno por mapa, aplicado também quando a camada nasce depois
const estados = new WeakMap<MapaGl, { visivel: boolean; satelite: boolean }>();

function aplicarContorno(mapa: MapaGl): void {
  const { visivel, satelite } = estados.get(mapa) ?? { visivel: false, satelite: false };
  if (!mapa.getLayer(ID_CONTORNO)) return;
  mapa.setPaintProperty(ID_CONTORNO, 'line-color', visivel && satelite ? '#ffffff' : '#1b1f1d');
  mapa.setPaintProperty(ID_CONTORNO, 'line-opacity', visivel ? (satelite ? 0.85 : 0.55) : 0.06);
  mapa.setPaintProperty(ID_CONTORNO, 'line-width', visivel ? 1.2 : 1);
}

/** Realça (ou volta ao sutil) o contorno dos hexágonos; vale também para a camada criada depois. */
export function mostrarHexagonos(mapa: MapaGl, visivel: boolean, satelite: boolean): void {
  estados.set(mapa, { visivel, satelite });
  aplicarContorno(mapa);
}

/**
 * Mapa de calor: preenche os hexágonos visíveis num canvas fora da tela, e o canvas
 * sobreposto recebe esse desenho com desfoque, de modo que vizinhos viram degradê.
 * Redesenha a cada `move` (1 vez por frame); a agregação por resolução é memoizada.
 * Também mantém a fonte/camada de contorno (chamar após `load`). Retorna a função de limpeza.
 */
export function criarCamadaCalor(mapa: MapaGl, canvas: HTMLCanvasElement, hexagonos: HexagonoResumo[]): () => void {
  const ctx = canvas.getContext('2d');
  const fora = document.createElement('canvas');
  const ctxFora = fora.getContext('2d');
  if (!ctx || !ctxFora) return () => {};

  const memo = new Map<number, Celula[]>();
  const celulasDe = (res: number) => {
    let c = memo.get(res);
    if (!c) memo.set(res, (c = agrupar(hexagonos, res)));
    return c;
  };
  let resAtual = 0;
  const filtroNoCanvas = 'filter' in ctx; // Safari antigo não tem: cai para CSS filter no elemento
  let quadro = 0;

  function desenhar() {
    quadro = 0;
    const dpr = window.devicePixelRatio || 1;
    const cont = mapa.getContainer();
    const largura = Math.round(cont.clientWidth * dpr);
    const altura = Math.round(cont.clientHeight * dpr);
    if (canvas.width !== largura || canvas.height !== altura) {
      canvas.width = fora.width = largura;
      canvas.height = fora.height = altura;
    }
    ctx!.clearRect(0, 0, largura, altura);
    ctxFora!.clearRect(0, 0, largura, altura);

    const res = resolucaoDoZoom(mapa.getZoom());
    const celulas = celulasDe(res);
    if (res !== resAtual) {
      resAtual = res;
      definirContornos(mapa, celulas);
    }
    // culling antes de projetar: só células cujo centro cai no bbox do mapa + 2 arestas
    const bb = mapa.getBounds();
    const mLat = (getHexagonEdgeLengthAvg(res, 'm') * 2) / 111320;
    const mLng = mLat / Math.max(Math.cos((((bb.getNorth() + bb.getSouth()) / 2) * Math.PI) / 180), 0.01);
    const visiveis = celulas.filter(
      (c) => c.lat >= bb.getSouth() - mLat && c.lat <= bb.getNorth() + mLat && c.lng >= bb.getWest() - mLng && c.lng <= bb.getEast() + mLng,
    );
    const projetadas = visiveis.map((c) => c.pts.map(([lng, lat]) => mapa.project([lng, lat])));
    const a = projetadas[0]?.[0];
    const b = projetadas[0]?.[1];
    const aresta = a && b ? Math.hypot(a.x - b.x, a.y - b.y) : 0; // px CSS
    const blur = Math.max(aresta * BLUR_POR_ARESTA, 1.5);
    const margem = aresta * 2;

    ctxFora!.lineWidth = dpr;
    ctxFora!.lineJoin = 'round';
    projetadas.forEach((pts, i) => {
      const xs = pts.map((p) => p.x);
      const ys = pts.map((p) => p.y);
      if (
        Math.max(...xs) < -margem ||
        Math.min(...xs) > cont.clientWidth + margem ||
        Math.max(...ys) < -margem ||
        Math.min(...ys) > cont.clientHeight + margem
      )
        return; // fora da viewport
      ctxFora!.beginPath();
      pts.forEach((p, k) => (k ? ctxFora!.lineTo(p.x * dpr, p.y * dpr) : ctxFora!.moveTo(p.x * dpr, p.y * dpr)));
      ctxFora!.closePath();
      ctxFora!.fillStyle = ctxFora!.strokeStyle = visiveis[i].cor; // traço da mesma cor sela frestas entre hexágonos
      ctxFora!.fill();
      ctxFora!.stroke();
    });

    ctx!.globalAlpha = OPACIDADE;
    if (filtroNoCanvas) ctx!.filter = `blur(${blur * dpr}px)`;
    else canvas.style.filter = `blur(${blur}px)`;
    ctx!.drawImage(fora, 0, 0);
    if (filtroNoCanvas) ctx!.filter = 'none';
  }

  const agendar = () => {
    if (!quadro) quadro = requestAnimationFrame(desenhar);
  };
  mapa.on('move', agendar);
  mapa.on('resize', agendar);
  agendar();

  return () => {
    mapa.off('move', agendar);
    mapa.off('resize', agendar);
    cancelAnimationFrame(quadro);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
  };
}
