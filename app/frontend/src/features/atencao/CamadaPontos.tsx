import { useEffect, useRef, useState } from 'react';
import type { Map as MapaGl, GeoJSONSource, ExpressionSpecification, MapMouseEvent, PointLike } from 'maplibre-gl';
import { Alert, BottomSheet, Button, Fab, Mira, TRACOS_PICTOGRAMA, type NomePictograma } from '../../design-system';
import type { Gravidade, Ponto, TipoPonto } from '../../shared/tipos';
import { ROTULO_TIPO } from './api';
import { ListaPontos, MSG_OCULTADO } from './ListaPontos';
import { NovoPontoSheet } from './NovoPontoSheet';
import { usePontos } from './usePontos';

export const FONTE_PONTOS = 'pontos';
const CAMADAS = ['pontos-grupo', 'pontos-pin'];
const TODAS = ['pontos-grupo', 'pontos-grupo-miolo', 'pontos-grupo-n', 'pontos-pin'];
const NUM: Record<Gravidade, number> = { baixa: 1, media: 2, alta: 3 };
const ANEL: Record<Gravidade, number> = { baixa: 4, media: 6, alta: 8 }; // espessura também diferencia (não só cor)
const GRAVIDADES: Gravidade[] = ['baixa', 'media', 'alta'];
const MARGEM_TOQUE = 12;

const token = (nome: string) => getComputedStyle(document.documentElement).getPropertyValue(nome).trim();

/** Ícone do pin: círculo branco com anel na cor da gravidade e pictograma do tipo (grade 24 escalada para 64px). */
function desenharPin(tipo: NomePictograma, anel: string, espessura: number): ImageData {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const ctx = c.getContext('2d') as CanvasRenderingContext2D;
  ctx.beginPath();
  ctx.arc(32, 32, 32 - espessura / 2, 0, Math.PI * 2);
  ctx.fillStyle = '#fff';
  ctx.fill();
  ctx.lineWidth = espessura;
  ctx.strokeStyle = anel;
  ctx.stroke();
  ctx.translate(16, 16);
  ctx.scale(1.33, 1.33);
  ctx.strokeStyle = token('--texto');
  ctx.lineWidth = 2;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  for (const d of TRACOS_PICTOGRAMA[tipo]) ctx.stroke(new Path2D(d));
  return ctx.getImageData(0, 0, 64, 64);
}

const corGravidade = (g: Gravidade) => token(`--gravidade-${g}`);

const porGravidade = (campo: ExpressionSpecification, valores: [string, string, string]): ExpressionSpecification =>
  ['match', campo, 1, valores[0], 2, valores[1], valores[2]];

function montarCamadas(mapa: MapaGl) {
  const cores = GRAVIDADES.map(corGravidade) as [string, string, string];
  const tipos = Object.keys(TRACOS_PICTOGRAMA) as NomePictograma[];
  for (const t of tipos)
    GRAVIDADES.forEach((g) =>
      mapa.addImage(`pin-${t}-${g}`, desenharPin(t, corGravidade(g), ANEL[g]), { pixelRatio: 2 }),
    );

  mapa.addSource(FONTE_PONTOS, {
    type: 'geojson',
    data: { type: 'FeatureCollection', features: [] },
    cluster: true,
    clusterRadius: 50,
    clusterMaxZoom: 16,
    clusterProperties: { maxG: ['max', ['get', 'g']] },
  });

  const raio = (menos: number): ExpressionSpecification => [
    'step',
    ['get', 'point_count'],
    18 - menos,
    10,
    22 - menos,
    50,
    28 - menos,
  ];
  // anel na cor da maior gravidade + miolo branco com a contagem (contraste AA do número)
  mapa.addLayer({
    id: 'pontos-grupo',
    type: 'circle',
    source: FONTE_PONTOS,
    filter: ['has', 'point_count'],
    paint: { 'circle-color': porGravidade(['get', 'maxG'], cores), 'circle-radius': raio(0) },
  });
  mapa.addLayer({
    id: 'pontos-grupo-miolo',
    type: 'circle',
    source: FONTE_PONTOS,
    filter: ['has', 'point_count'],
    paint: { 'circle-color': '#ffffff', 'circle-radius': raio(5) },
  });
  // reaproveita a fonte de glifos do estilo base: um nome inexistente no servidor deixaria o número em branco
  const fonte = mapa.getStyle().layers.map((l) => (l.layout as Record<string, unknown> | undefined)?.['text-font']).find(Boolean);
  mapa.addLayer({
    id: 'pontos-grupo-n',
    type: 'symbol',
    source: FONTE_PONTOS,
    filter: ['has', 'point_count'],
    layout: {
      'text-field': ['get', 'point_count_abbreviated'],
      'text-size': 14,
      'text-allow-overlap': true,
      ...(fonte ? { 'text-font': fonte as string[] } : {}),
    },
    paint: { 'text-color': token('--texto') },
  });
  mapa.addLayer({
    id: 'pontos-pin',
    type: 'symbol',
    source: FONTE_PONTOS,
    filter: ['!', ['has', 'point_count']],
    layout: {
      'icon-image': ['concat', 'pin-', ['get', 'tipo'], '-', ['get', 'gravidade']],
      'icon-allow-overlap': true,
    },
    paint: { 'icon-opacity': ['case', ['get', 'confirmado'], 1, 0.6] }, // não confirmado = mais leve
  });
}

function removerCamadas(mapa: MapaGl) {
  try {
    ['pontos-grupo-n', 'pontos-grupo-miolo', ...CAMADAS].forEach((id) => mapa.getLayer(id) && mapa.removeLayer(id));
    if (mapa.getSource(FONTE_PONTOS)) mapa.removeSource(FONTE_PONTOS);
    mapa.listImages().filter((i) => i.startsWith('pin-')).forEach((i) => mapa.removeImage(i));
  } catch {
    // mapa já removido
  }
}

/** Feature de ponto/grupo sob o toque (com margem para dedo). Também usada pelo mapa para não abrir o hexágono. */
export function pontoNoToque(mapa: MapaGl, ponto: { x: number; y: number }) {
  const caixa: [PointLike, PointLike] = [
    [ponto.x - MARGEM_TOQUE, ponto.y - MARGEM_TOQUE],
    [ponto.x + MARGEM_TOQUE, ponto.y + MARGEM_TOQUE],
  ];
  const layers = CAMADAS.filter((id) => mapa.getLayer(id) && mapa.getLayoutProperty(id, 'visibility') !== 'none');
  if (!layers.length) return undefined;
  return mapa.queryRenderedFeatures(caixa, { layers })[0];
}

function CamadaPontos({
  mapa,
  pontos,
  visivel,
  tipo,
  onPonto,
}: {
  mapa: MapaGl;
  pontos: Ponto[];
  visivel: boolean;
  tipo: TipoPonto | null;
  onPonto: (p: Ponto) => void;
}) {
  const ref = useRef({ pontos, onPonto, visivel });
  ref.current = { pontos, onPonto, visivel };

  useEffect(() => {
    montarCamadas(mapa);
    function tocar(e: MapMouseEvent) {
      const f = pontoNoToque(mapa, e.point);
      if (!f || !ref.current.visivel) return;
      if (f.properties.cluster_id !== undefined) {
        const fonte = mapa.getSource(FONTE_PONTOS) as GeoJSONSource;
        const centro = (f.geometry as unknown as { coordinates: [number, number] }).coordinates;
        fonte.getClusterExpansionZoom(f.properties.cluster_id).then(
          (zoom) => mapa.easeTo({ center: centro, zoom }),
          () => mapa.easeTo({ center: centro, zoom: mapa.getZoom() + 2 }),
        );
        return;
      }
      const p = ref.current.pontos.find((x) => x.id === f.properties.id);
      if (p) ref.current.onPonto(p);
    }
    mapa.on('click', tocar);
    return () => {
      mapa.off('click', tocar);
      removerCamadas(mapa);
    };
  }, [mapa]);

  useEffect(() => {
    (mapa.getSource(FONTE_PONTOS) as GeoJSONSource | undefined)?.setData({
      type: 'FeatureCollection',
      features: pontos
        .filter((p) => !tipo || p.tipo === tipo)
        .map((p) => ({
          type: 'Feature',
          geometry: { type: 'Point', coordinates: [p.lng, p.lat] },
          properties: { id: p.id, tipo: p.tipo, gravidade: p.gravidade, g: NUM[p.gravidade], confirmado: p.confirmado },
        })),
    });
  }, [mapa, pontos, tipo]);

  useEffect(() => {
    // depende de `mapa` para reaplicar após o remonte das camadas (o efeito de montagem roda antes)
    for (const id of TODAS) if (mapa.getLayer(id)) mapa.setLayoutProperty(id, 'visibility', visivel ? 'visible' : 'none');
  }, [mapa, visivel]);

  return null;
}

type Etapa = 'ocioso' | 'posicionar' | 'formulario';

interface PontosNoMapaProps {
  mapa: MapaGl;
  /** Muda quando algo foi criado/confirmado em outro lugar: recarrega os pins. */
  versao: number;
  onMudou: () => void;
  /** false esconde pins/bolhas e desliga o toque neles (Fab "Relatar" segue ativo). */
  visivel?: boolean;
  /** Só este tipo no mapa; null/undefined = todos. */
  tipo?: TipoPonto | null;
}

/** Pins (com agrupamento), detalhe do pin tocado e fluxo de relatar: Fab > mira no centro do mapa > formulário. */
export function PontosNoMapa({ mapa, versao, onMudou, visivel = true, tipo = null }: PontosNoMapaProps) {
  const { pontos, erro } = usePontos(mapa, versao);
  const [aberto, setAberto] = useState<Ponto | null>(null);
  const [etapa, setEtapa] = useState<Etapa>('ocioso');
  const [local, setLocal] = useState<{ lat: number; lng: number } | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);
  const [geoErro, setGeoErro] = useState<string | null>(null);

  function confirmarLocal() {
    const { lat, lng } = mapa.getCenter();
    setLocal({ lat, lng });
    setEtapa('formulario');
  }

  function usarMinhaLocalizacao() {
    setGeoErro(null);
    if (!navigator.geolocation) return setGeoErro('Este aparelho não informa a localização. Mova o mapa até o local.');
    navigator.geolocation.getCurrentPosition(
      (pos) => mapa.easeTo({ center: [pos.coords.longitude, pos.coords.latitude], zoom: 17 }),
      () => setGeoErro('Sem permissão de localização. Mova o mapa até o local.'),
      { timeout: 10000 },
    );
  }

  function criado(mensagem: string) {
    setEtapa('ocioso');
    setAviso(mensagem);
    onMudou();
  }

  useEffect(() => {
    if (!aviso) return;
    const t = setTimeout(() => setAviso(null), 7000);
    return () => clearTimeout(t);
  }, [aviso]);

  return (
    <>
      <CamadaPontos mapa={mapa} pontos={pontos} visivel={visivel} tipo={tipo} onPonto={setAberto} />
      {erro && <Alert tom="erro">{erro}</Alert>}
      {aviso && <Alert tom="info">{aviso}</Alert>}
      {etapa === 'ocioso' && <Fab icone="plus" rotulo="Relatar" onClick={() => { setAviso(null); setEtapa('posicionar'); }} />}
      {etapa === 'posicionar' && (
        <>
          <Mira />
          <div className="mira-barra" role="region" aria-label="Escolher o local do relato">
            <p>Mova o mapa até o local. A ponta do pin marca o lugar.</p>
            {geoErro && <Alert tom="atencao">{geoErro}</Alert>}
            <Button variant="secondary" onClick={usarMinhaLocalizacao}>
              Usar minha localização
            </Button>
            <div className="acoes">
              <Button variant="ghost" onClick={() => setEtapa('ocioso')}>
                Cancelar
              </Button>
              <Button onClick={confirmarLocal}>Confirmar local</Button>
            </div>
          </div>
        </>
      )}
      <NovoPontoSheet
        aberto={etapa === 'formulario'}
        local={local}
        onMudarLocal={() => setEtapa('posicionar')}
        onFechar={() => setEtapa('ocioso')}
        onCriado={criado}
      />
      <BottomSheet aberto={aberto !== null} titulo={aberto ? ROTULO_TIPO[aberto.tipo] : 'Ponto de atenção'} onFechar={() => setAberto(null)}>
        {aberto && (
          <ListaPontos
            pontos={[aberto]}
            onMudou={onMudou}
            onOcultado={() => {
              setAberto(null);
              setAviso(MSG_OCULTADO);
            }}
          />
        )}
      </BottomSheet>
    </>
  );
}
