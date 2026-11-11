import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from 'react';
import { Map as MapaMl, setWorkerUrl, type Map as MapaGl } from 'maplibre-gl';
import urlWorker from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url';
import 'maplibre-gl/dist/maplibre-gl.css';
import { latLngToCell } from 'h3-js';
import { Alert, BotaoMapa, BottomSheet, Button, Legenda, MapaPalco, Spinner } from '../../design-system';
import { PinCasa } from '../moradia/PinCasa';
import { CamadaMembros } from '../localizacao/CamadaMembros';
import { pontoNoToque, PontosNoMapa } from '../atencao/CamadaPontos';
import { criarCamadaCalor, mostrarHexagonos } from './CamadaCalor';
import { definirBase } from './CamadaBase';
import { destacarHexagono } from './Destaque';
import { lerCamadas, PainelCamadas, salvarCamadas, type Camadas } from './PainelCamadas';
import { GRADIENTE_CSS } from './cor';
import { DetalheHexagono } from './DetalheHexagono';
import { useHexagonos } from './useHexagonos';

// o Vite não resolve o worker padrão do MapLibre (404): empacota e informa a URL
setWorkerUrl(urlWorker);

const ESTILO = 'https://basemaps.cartocdn.com/gl/positron-gl-style/style.json';
const SAO_PAULO: [number, number] = [-46.63, -23.55]; // [lng, lat]
const RESOLUCAO = 9;

/** Instância do MapLibre (null até o mapa carregar). Outros features leem com `useMapa()` e desenham por cima. */
const MapaContexto = createContext<MapaGl | null>(null);
export const useMapa = () => useContext(MapaContexto);

/** `children` é montado só com o mapa pronto, dentro do `MapaContexto`. */
export function MapaScreen({ children }: { children?: ReactNode }) {
  const baseRef = useRef<HTMLDivElement>(null);
  const centrou = useRef(false); // centralizar na casa só na primeira carga
  const calorRef = useRef<HTMLCanvasElement>(null);
  const [mapa, setMapa] = useState<MapaGl | null>(null);
  const [selecionado, setSelecionado] = useState<string | null>(null);
  const [carga, recarregar] = useHexagonos();
  const [versao, setVersao] = useState(0);
  const [camadas, setCamadas] = useState<Camadas>(lerCamadas);
  const [painel, setPainel] = useState(false);
  const mudarCamadas = (c: Camadas) => {
    setCamadas(c);
    salvarCamadas(c);
  };
  // criou/confirmou ponto: recarrega pins, detalhe aberto e score dos hexágonos
  const mudou = () => {
    setVersao((v) => v + 1);
    recarregar();
  };

  useEffect(() => {
    const m = new MapaMl({
      container: baseRef.current as HTMLDivElement,
      style: ESTILO,
      center: SAO_PAULO,
      zoom: 13,
      minZoom: 10,
      maxZoom: 17,
      attributionControl: { compact: false },
    });
    m.on('load', () => setMapa(m));
    m.on('click', (e) => !pontoNoToque(m, e.point) && setSelecionado(latLngToCell(e.lngLat.lat, e.lngLat.lng, RESOLUCAO)));
    return () => {
      setMapa(null);
      centrou.current = false;
      m.remove();
    };
  }, []);

  const dados = carga.status === 'ok' ? carga.dados : null;

  const erro = carga.status === 'erro' ? carga.mensagem : carga.status === 'ok' ? carga.erro : undefined;

  useEffect(() => {
    if (!mapa || !dados || centrou.current) return;
    centrou.current = true;
    if (dados.casa) mapa.jumpTo({ center: [dados.casa.lng, dados.casa.lat] });
  }, [mapa, dados]);

  useEffect(() => {
    if (!mapa || !dados || !calorRef.current) return;
    return criarCamadaCalor(mapa, calorRef.current, dados.hexagonos);
  }, [mapa, dados]);

  const satelite = camadas.base === 'satelite';
  useEffect(() => {
    if (mapa) definirBase(mapa, camadas.base);
  }, [mapa, camadas.base]);
  useEffect(() => {
    if (mapa) mostrarHexagonos(mapa, camadas.hexagonos, satelite);
  }, [mapa, camadas.hexagonos, satelite]);
  useEffect(() => {
    if (mapa) destacarHexagono(mapa, selecionado, satelite);
  }, [mapa, selecionado, satelite]);
  useEffect(() => {
    if (calorRef.current) calorRef.current.hidden = !camadas.calor;
  }, [mapa, camadas.calor]);

  return (
    <>
      <MapaPalco baseRef={baseRef} calorRef={calorRef}>
        <h1 className="sr-only">Mapa de atenção</h1>
        {camadas.calor && <Legenda titulo="Escala de atenção" de="Baixa" ate="Elevada" gradiente={GRADIENTE_CSS} />}
        <BotaoMapa icone="camadas" rotulo="Camadas do mapa" ativo={painel} onClick={() => setPainel(true)} />
        {carga.status === 'carregando' && (
          <Alert tom="info">
            <Spinner rotulo="Carregando mapa de atenção" /> Carregando…
          </Alert>
        )}
        {erro && (
          <Alert tom="erro">
            {erro}{' '}
            <Button variant="secondary" onClick={recarregar}>
              Tentar de novo
            </Button>
          </Alert>
        )}
        {mapa && dados?.casa && <PinCasa mapa={mapa} casa={dados.casa} />}
        {mapa && <PontosNoMapa mapa={mapa} versao={versao} onMudou={mudou} visivel={camadas.pontos} tipo={camadas.tipo} />}
        {mapa && camadas.membros && <CamadaMembros mapa={mapa} />}
      </MapaPalco>
      <MapaContexto.Provider value={mapa}>{mapa && children}</MapaContexto.Provider>
      <BottomSheet aberto={painel} titulo="Camadas do mapa" onFechar={() => setPainel(false)}>
        <PainelCamadas camadas={camadas} onMudar={mudarCamadas} />
      </BottomSheet>
      <BottomSheet aberto={selecionado !== null} titulo="Atenção nesta área" onFechar={() => setSelecionado(null)}>
        {selecionado && <DetalheHexagono key={versao} h3={selecionado} onMudou={mudou} />}
      </BottomSheet>
    </>
  );
}
