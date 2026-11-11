import { cellToBoundary } from 'h3-js';
import type { GeoJSONSource, Map as MapaGl } from 'maplibre-gl';
import { abaixoDosPontos } from './CamadaBase';

const ID = 'hex-destaque';

/** Contorno grosso no hexágono selecionado (`null` limpa; chamar após `load`). Acima do contorno, abaixo dos pins. */
export function destacarHexagono(mapa: MapaGl, h3: string | null, satelite: boolean): void {
  const pts = h3 ? cellToBoundary(h3, true) : [];
  const dados = {
    type: 'FeatureCollection' as const,
    features: h3 ? [{ type: 'Feature' as const, properties: {}, geometry: { type: 'Polygon' as const, coordinates: [[...pts, pts[0]]] } }] : [],
  };
  const fonte = mapa.getSource(ID) as GeoJSONSource | undefined;
  if (fonte) fonte.setData(dados);
  else mapa.addSource(ID, { type: 'geojson', data: dados });
  const antes = abaixoDosPontos(mapa);
  if (!mapa.getLayer(ID)) mapa.addLayer({ id: ID, type: 'line', source: ID, layout: { 'line-join': 'round' }, paint: { 'line-width': 3 } }, antes);
  else mapa.moveLayer(ID, antes); // contorno criado depois não cobre o destaque
  mapa.setPaintProperty(ID, 'line-color', satelite ? '#ffffff' : '#1b1f1d');
}
