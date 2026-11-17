/* node teste_sim.js: contagem regressiva, "CHEGANDO" no 0, reinício pelo intervalo da folha, 875P sem serviço no domingo */
const assert = require("assert");
const { iniciar, avancar, linhasTela, LINHAS } = require("./sim.js");
const seg = (h, m = 0, d = 0) => new Date(2026, 10, 16 + d, h, m).getTime(); // 16/11/2026 = segunda
let s = iniciar(seg(7, 30), () => 0.5), viuChegando = false, ant = linhasTela(s)[0], reinicios = 0;
for (let i = 0; i < 60 * 3; i++) {
  avancar(s, 60000 / 4);
  const l = linhasTela(s)[0];
  viuChegando ||= l.chegando;
  if (!l.chegando && ant.chegando) reinicios++;
  ant = l;
  const m = parseInt(l.rotulo);
  assert(l.chegando || (m >= 1 && m <= 10), "pico manhã 175P: no máximo M+ = 10 min, veio " + l.rotulo);
}
assert(viuChegando && reinicios >= 2, "deveria chegar e reiniciar várias vezes");
const dom = linhasTela(iniciar(seg(11, 0, 6), () => 0.5));
assert(dom[2].sem && !dom[0].sem, "875P não opera aos domingos");
assert(LINHAS.length === 4);
console.log("sim ok");
