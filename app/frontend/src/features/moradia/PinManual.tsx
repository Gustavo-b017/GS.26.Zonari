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
  const [buscando, setBuscando] = useState(false);
  const [aviso, setAviso] = useState<string | null>(null);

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

  function usarMinhaLocalizacao() {
    setAviso(null);
    if (!navigator.geolocation) {
      setAviso('Seu aparelho não oferece localização. Arraste o mapa até sua casa.');
      return;
    }
    setBuscando(true);
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => {
        setBuscando(false);
        mapaRef.current?.jumpTo({ center: [coords.longitude, coords.latitude], zoom: 17 });
      },
      (e) => {
        setBuscando(false);
        setAviso(
          e.code === e.PERMISSION_DENIED
            ? 'A localização está bloqueada neste aparelho. Arraste o mapa até sua casa.'
            : 'Não conseguimos obter sua localização agora. Arraste o mapa até sua casa.',
        );
      },
      { enableHighAccuracy: true, timeout: 10000 },
    );
  }

  return (
    <>
      <p>Arraste o mapa até o pino ficar sobre sua casa.</p>
      {falhou ? (
        <Alert tom="erro">Não conseguimos carregar o mapa neste aparelho. Volte e digite o endereço.</Alert>
      ) : (
        <MapaFixo ref={elMapa} rotulo="Mapa para marcar sua casa" />
      )}
      {aviso && <Alert tom="atencao">{aviso}</Alert>}
      <Button variant="secondary" block loading={buscando} disabled={falhou} onClick={usarMinhaLocalizacao}>
        Usar minha localização
      </Button>
      <Button block loading={ocupado} disabled={falhou} onClick={marcar}>
        Minha casa é aqui
      </Button>
    </>
  );
}
