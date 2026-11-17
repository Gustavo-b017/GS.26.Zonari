/* Texturas em canvas: placa de rota (MDF gravado, MESMO layout e texto de cad/maquete_laser.py:placa_rota) e tela e-ink 800x480 (7,5"). */
const PX = 20; // px por mm da placa (32 x 40 mm)

function desenharPlaca(cv, dados) {
  const W = 32, H = 40, MARG = 3.8, EM = 1.5, c = cv.getContext("2d");
  cv.width = W * PX; cv.height = H * PX;
  const g = c.createLinearGradient(0, 0, cv.width, cv.height);
  g.addColorStop(0, "#d9b98b"); g.addColorStop(1, "#c9a373");
  c.fillStyle = g; c.fillRect(0, 0, cv.width, cv.height);
  for (let i = 0; i < 26; i++) { c.fillStyle = `rgba(110,70,30,${0.03 + (i % 3) * 0.015})`; c.fillRect(0, (i * 53) % cv.height, cv.width, 2); } // veio do MDF
  c.fillStyle = "#4a2c14"; c.strokeStyle = "#4a2c14"; c.textBaseline = "alphabetic";
  const f = (mm, bold) => (c.font = `${bold ? "bold " : ""}${mm * PX}px Arial, Helvetica, sans-serif`);
  c.lineWidth = 0.3 * PX; // moldura dupla gravada
  c.strokeRect(MARG * PX, MARG * PX, (W - 2 * MARG) * PX, (H - 2 * MARG) * PX);
  c.lineWidth = 0.15 * PX; c.strokeRect((MARG + 0.6) * PX, (MARG + 0.6) * PX, (W - 2 * MARG - 1.2) * PX, (H - 2 * MARG - 1.2) * PX);
  const xi = (MARG + 1.3) * PX, wi = (W - 2 * MARG - 2.6) * PX;
  let y = (MARG + 0.3 + 1.0) * PX; // topo da area util (medidas em mm de cima para baixo, como o CAD)
  icone(c, xi, y, 7 * PX);
  f(2.4, true); c.fillText("PARADA", xi + 8.6 * PX, y + 3.2 * PX);
  y += 7.4 * PX; f(EM, false);
  quebrar(c, dados.ponto, wi).forEach((ln) => { c.fillText(ln, xi, y); y += (EM + 0.4) * PX; });
  c.fillRect(xi, y - 0.3 * PX, wi, 0.2 * PX); y += 2.1 * PX; // regua e primeira linha
  dados.linhas.forEach(([n, d]) => {
    f(1.8, true); c.fillText(n, xi, y);
    f(EM, false); c.fillText(d, xi, y + 1.9 * PX);
    y += 4.5 * PX;
  });
  c.fillStyle = "#1f6f4a"; f(1.9, true); c.textAlign = "center"; c.fillText("zonari", cv.width / 2, (H - 1.1) * PX); c.textAlign = "left"; // marca na margem (só virtual)
}

function quebrar(c, texto, maxw) {
  const out = []; let atual = "";
  texto.split(" ").forEach((w) => { const t = (atual + " " + w).trim(); if (c.measureText(t).width <= maxw || !atual) atual = t; else { out.push(atual); atual = w; } });
  return out.concat(atual);
}

function icone(c, x, y, s) { // ônibus de frente: carroceria, para-brisa, faróis e rodas
  c.save(); c.translate(x, y); c.lineWidth = 0.25 * PX;
  c.beginPath(); c.roundRect(0.1 * s, 0.05 * s, 0.8 * s, 0.62 * s, 0.1 * s); c.stroke();
  c.fillRect(0.2 * s, 0.14 * s, 0.6 * s, 0.22 * s);
  c.fillRect(0.2 * s, 0.47 * s, 0.1 * s, 0.1 * s); c.fillRect(0.7 * s, 0.47 * s, 0.1 * s, 0.1 * s);
  c.fillRect(0.2 * s, 0.68 * s, 0.14 * s, 0.14 * s); c.fillRect(0.66 * s, 0.68 * s, 0.14 * s, 0.14 * s);
  c.restore();
}

/* e-ink: preto/branco + 1 cor de destaque (vermelho). `modo`: "normal" | "preto" | "branco" (flash de refresh). */
function desenharTela(cv, st) {
  const c = cv.getContext("2d"), W = (cv.width = 800), H = (cv.height = 480);
  c.fillStyle = st.modo === "preto" ? "#111" : "#ecebe4"; c.fillRect(0, 0, W, H);
  if (st.modo !== "normal") return;
  const ink = "#161616", acc = "#c0392b";
  c.fillStyle = ink; c.fillRect(0, 0, W, 64);
  c.fillStyle = "#ecebe4"; c.font = "bold 30px Arial, sans-serif"; c.textBaseline = "middle";
  c.fillText(st.ponto, 20, 33); c.textAlign = "right"; c.fillText(st.hora, W - 20, 33); c.textAlign = "left";
  st.linhas.forEach((l, i) => {
    const y = 64 + i * 88;
    c.fillStyle = ink; c.font = "bold 38px Arial, sans-serif"; c.fillText(l.n, 20, y + 34);
    c.font = "26px Arial, sans-serif"; c.fillText(l.d, 20, y + 68);
    c.textAlign = "right"; c.fillStyle = l.chegando ? acc : ink;
    c.font = l.sem ? "24px Arial, sans-serif" : "bold " + (l.chegando ? 44 : 52) + "px Arial, sans-serif";
    c.fillText(l.rotulo, W - 20, y + 44); c.textAlign = "left";
    c.fillStyle = ink; c.fillRect(20, y + 86, W - 40, 2);
  });
  c.fillStyle = ink; c.font = "20px Arial, sans-serif"; c.textBaseline = "alphabetic";
  c.fillText("SIMULAÇÃO · intervalos da folha SPTrans · " + st.vel + "x", 20, H - 12);
}
