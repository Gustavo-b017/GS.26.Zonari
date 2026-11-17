/* Simulação das chegadas: 4 linhas REAIS da folha da SPTrans (campo/folha_rotas.jpg, gerada em 14/05/2026).
   iv = [M-, M+, T-, T+] em minutos: intervalo mínimo/máximo no pico da manhã (5h-9h) e da tarde (16h-20h), só em dia útil.
   Fora do pico (e sáb/dom) a folha não traz intervalo: usa o MAIOR da folha (M+ ou T+) [premissa da simulação]. */
const LINHAS = [
  { n: "175P/10", d: "ANA ROSA", dias: "Útil Sáb Dom", iv: [7, 10, 8, 15], ops: ["util", "sab", "dom"] },
  { n: "875A/10", d: "PERDIZES", dias: "Útil Sáb Dom", iv: [8, 30, 15, 30], ops: ["util", "sab", "dom"] },
  { n: "875P/10", d: "METRÔ ANA ROSA", dias: "Útil Sáb", iv: [10, 30, 15, 20], ops: ["util", "sab"] },
  { n: "975A/10", d: "METRÔ ANA ROSA", dias: "Útil Sáb Dom", iv: [12, 20, 20, 60], ops: ["util", "sab", "dom"] },
];
const MIN = 60000;
const tipoDia = (dt) => (dt.getDay() === 0 ? "dom" : dt.getDay() === 6 ? "sab" : "util");

/* intervalo (min) sorteado para a linha na hora/dia de `dt` */
function intervalo(l, dt, rnd) {
  const h = dt.getHours() + dt.getMinutes() / 60, util = tipoDia(dt) === "util";
  let [a, b] = [Math.max(l.iv[1], l.iv[3]), Math.max(l.iv[1], l.iv[3])];
  if (util && h >= 5 && h < 9) [a, b] = [l.iv[0], l.iv[1]];
  else if (util && h >= 16 && h < 20) [a, b] = [l.iv[2], l.iv[3]];
  return a + Math.floor(rnd() * (b - a + 1));
}

/* estado: { t: ms simulado, prox: [ms da próxima chegada por linha, null = sem serviço hoje] } */
function iniciar(t0, rnd = Math.random) {
  const dt = new Date(t0);
  return { t: t0, rnd, prox: LINHAS.map((l) => (l.ops.includes(tipoDia(dt)) ? t0 + (1 + Math.floor(rnd() * intervalo(l, dt, rnd))) * MIN : null)) };
}

/* avança `ms` simulados; ao fim da janela "chegando" (1 min) agenda a chegada seguinte pelo intervalo da hora */
function avancar(s, ms) {
  s.t += ms;
  LINHAS.forEach((l, i) => {
    while (s.prox[i] !== null && s.t >= s.prox[i] + MIN) s.prox[i] += intervalo(l, new Date(s.prox[i]), s.rnd) * MIN;
  });
}

/* texto de cada linha no display: { n, d, rotulo, chegando } */
function linhasTela(s) {
  return LINHAS.map((l, i) => {
    if (s.prox[i] === null) return { n: l.n, d: l.d, rotulo: "sem serviço hoje", chegando: false, sem: true };
    const rem = Math.ceil((s.prox[i] - s.t) / MIN);
    return { n: l.n, d: l.d, rotulo: rem <= 0 ? "CHEGANDO" : rem + " min", chegando: rem <= 0 };
  });
}

if (typeof module !== "undefined") module.exports = { LINHAS, iniciar, avancar, linhasTela, intervalo, tipoDia };
