import { useEffect, useRef, useState } from 'react';
import { Map as MapLibre, NavigationControl } from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import { Alert, Button, MapaFixo } from '../../design-system';

const ESTILO = 'https://basemaps.cartocdn.com/gl/positron-gl-style/style.json';
const CENTRO_SP: [number, number] = [-46.6333, -23.5505]; // [lng, lat]

interface PinManualProps {
  ocupado: boolean;
  onMarcar: (lat: number, lng: number) => void;
}

/** Mapa com pin fixo no centro: o morador arrasta o mapa até a casa e confirma o centro. */
export function PinManual({ ocupado, onMarcar }: PinManualProps) {
  const elMapa = useRef<HTMLDivElement>(null);
  const mapaRef = useRef<MapLibre | null>(null);
  const [falhou, setFalhou] = useState(false);

  useEffect(() => {
    if (!elMapa.current) return;
    try {
      const mapa = new MapLibre({ container: elMapa.current, style: ESTILO, center: CENTRO_SP, zoom: 13 });
      mapa.addControl(new NavigationControl({ showCompass: false }), 'top-right');
      mapaRef.current = mapa;
    } catch {
      setFalhou(true);
    }
    return () => {
      mapaRef.current?.remove();
      mapaRef.current = null;
    };
  }, []);

  function marcar() {
    const mapa = mapaRef.current;
    if (!mapa) return;
    const { lat, lng } = mapa.getCenter();
    onMarcar(lat, lng);
  }

  return (
    <>
      <p>Arraste o mapa até a sua casa. O pin fica no centro.</p>
      {falhou ? (
        <Alert tom="erro">Não conseguimos carregar o mapa neste aparelho. Volte e confirme o endereço.</Alert>
      ) : (
        <MapaFixo ref={elMapa} rotulo="Mapa para marcar sua casa" />
      )}
      <Button block loading={ocupado} disabled={falhou} onClick={marcar}>
        Minha casa é aqui
      </Button>
    </>
  );
}
