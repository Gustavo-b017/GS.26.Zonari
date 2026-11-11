import type { Map as MapaGl } from 'maplibre-gl';

export type Base = 'mapa' | 'satelite';

const ID_SATELITE = 'base-satelite';

/** Primeira camada de pontos de atenção (se já existe): hexágonos entram abaixo dela. */
export const abaixoDosPontos = (mapa: MapaGl): string | undefined => (mapa.getLayer('pontos-grupo') ? 'pontos-grupo' : undefined);

/** Troca o mapa base (chamar após `load`). O raster do satélite nasce na 1ª troca, abaixo dos rótulos (1ª camada `symbol`). */
export function definirBase(mapa: MapaGl, base: Base): void {
  if (!mapa.getLayer(ID_SATELITE)) {
    if (base === 'mapa') return;
    mapa.addSource(ID_SATELITE, {
      type: 'raster',
      tiles: ['https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'],
      tileSize: 256,
      maxzoom: 19,
      attribution: 'Imagens © Esri, Maxar, Earthstar Geographics',
    });
    const rotulos = mapa.getStyle().layers.find((l) => l.type === 'symbol')?.id;
    mapa.addLayer({ id: ID_SATELITE, type: 'raster', source: ID_SATELITE }, rotulos);
  }
  mapa.setLayoutProperty(ID_SATELITE, 'visibility', base === 'satelite' ? 'visible' : 'none');
}
