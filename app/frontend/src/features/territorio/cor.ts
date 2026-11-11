import type { Nivel } from '../../shared/tipos';

// Regra de cor (app/CONTRATO.md): 0 verde, 0,5 amarelo, 1 vermelho, interpolado.
const PARADAS: [number, [number, number, number]][] = [
  [0, [0x2e, 0xad, 0x5b]],
  [0.5, [0xf2, 0xc2, 0x30]],
  [1, [0xe0, 0x45, 0x3a]],
];

export const GRADIENTE_CSS = `linear-gradient(to right, ${PARADAS.map(([p, [r, g, b]]) => `rgb(${r} ${g} ${b}) ${p * 100}%`).join(', ')})`;

/** score (0..1, fora do intervalo é limitado) -> `rgb(r g b)`. */
export function corDoScore(score: number): string {
  const s = Math.min(1, Math.max(0, score));
  const i = s <= PARADAS[1][0] ? 0 : 1;
  const [p0, c0] = PARADAS[i];
  const [p1, c1] = PARADAS[i + 1];
  const t = (s - p0) / (p1 - p0);
  const [r, g, b] = c0.map((v, k) => Math.round(v + (c1[k] - v) * t));
  return `rgb(${r} ${g} ${b})`;
}

const ROTULO: Record<Nivel, string> = {
  baixo: 'Atenção baixa',
  moderado: 'Atenção moderada',
  elevado: 'Atenção elevada',
};

export const rotuloNivel = (nivel: Nivel): string => ROTULO[nivel];
