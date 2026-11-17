/* Cena three.js: GLB embutido (base64), texturas canvas na placa e na tela, câmera por atalhos, legenda, destaque por clique, simulação. */
const D = window.PROTO, $ = (id) => document.getElementById(id);
const TH = ZT;
const renderer = new TH.WebGLRenderer({ canvas: $("cena"), antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
const scene = new TH.Scene(); scene.background = new TH.Color(0xe6ebe6);
const camera = new TH.PerspectiveCamera(40, 1, 1, 2000);
const controls = new TH.OrbitControls(camera, renderer.domElement);
controls.enableDamping = true; controls.maxDistance = 400; controls.minDistance = 15;
scene.add(new TH.HemisphereLight(0xffffff, 0x8a8a80, 0.9));
const sol = new TH.DirectionalLight(0xffffff, 1.5); sol.position.set(120, 180, 140); scene.add(sol);
const sol2 = new TH.DirectionalLight(0xffffff, 0.9); sol2.position.set(-140, 100, -120); scene.add(sol2);
const w = (x, y, z) => new TH.Vector3(x, z, -y); // modelo (z para cima) -> mundo (y para cima)

const VISTAS = { // posição da câmera / alvo em mm do modelo
  frente: { p: [80, 0, 36], t: [0, 0, 35] }, tras: { p: [-42, 0, 30], t: [-10, 0, 30] },
  topo: { p: [84, -52, 170], t: [10, -17, 126] }, diagonal: { p: [170, -135, 125], t: [0, 0, 70] },
};
let alvo = null;
function vista(nome) {
  const v = VISTAS[nome]; alvo = { p: w(...v.p), t: w(...v.t) };
  document.querySelectorAll("[data-vista]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.vista === nome));
}
controls.addEventListener("start", () => { alvo = null; });

/* ---------- carga do modelo ---------- */
const comps = {}; D.componentes.forEach((c) => (comps[c.id] = { ...c, objs: [] }));
const noParaComp = {}; D.componentes.forEach((c) => c.nos.forEach((n) => (noParaComp[n] = c.id)));
const texPlaca = document.createElement("canvas"), texTela = document.createElement("canvas");
let telaTex, ledMat, raiz;

/* plano texturizado colado na face (normal = +X ou -X) de um nó; eixoX = direção do u da textura no modelo */
function plano(caixa, normal, eixoX, larg, alt, mat, comp) {
  const m = new TH.Mesh(new TH.PlaneGeometry(larg, alt), mat);
  const x = normal.x > 0 ? caixa.max.x + 0.03 : caixa.min.x - 0.03;
  m.matrix.makeBasis(eixoX, new TH.Vector3(0, 0, 1), normal);
  m.matrix.setPosition(x, (caixa.min.y + caixa.max.y) / 2, (caixa.min.z + caixa.max.z) / 2);
  m.matrixAutoUpdate = false; m.userData.comp = comp;
  return m;
}

function montar(gltf) {
  const modelo = gltf.scene, nos = {};
  modelo.traverse((o) => { if (o.isMesh) { const n = noParaComp[o.name] ? o.name : o.parent && o.parent.name; nos[n] = o; } });
  Object.entries(nos).forEach(([n, o]) => {
    o.material = o.material.clone(); o.userData.comp = noParaComp[n];
    if (n === "led_ponto") ledMat = o.material;
    comps[noParaComp[n]].objs.push(o);
  });
  modelo.updateMatrixWorld(true);
  const cx = (n) => new TH.Box3().setFromObject(nos[n]);
  const bp = cx("placa_rota"), bt = cx("tela_display"), sp = bp.getSize(new TH.Vector3()), st = bt.getSize(new TH.Vector3());
  desenharPlaca(texPlaca, { ponto: D.ponto, linhas: D.linhas });
  const tp = new TH.CanvasTexture(texPlaca); tp.colorSpace = TH.SRGBColorSpace; tp.anisotropy = 8;
  telaTex = new TH.CanvasTexture(texTela); telaTex.colorSpace = TH.SRGBColorSpace; telaTex.anisotropy = 8;
  const placa = plano(bp, new TH.Vector3(1, 0, 0), new TH.Vector3(0, 1, 0), sp.y, sp.z, new TH.MeshStandardMaterial({ map: tp, roughness: 0.85 }), "placa_rota");
  const tela = plano(bt, new TH.Vector3(-1, 0, 0), new TH.Vector3(0, -1, 0), st.y, st.z, new TH.MeshBasicMaterial({ map: telaTex }), "display");
  [placa, tela].forEach((m) => { modelo.add(m); comps[m.userData.comp].objs.push(m); });
  raiz = modelo; raiz.rotation.x = -Math.PI / 2; scene.add(raiz);
  $("carregando").hidden = true; vista("frente"); camera.position.copy(alvo.p); controls.target.copy(alvo.t); alvo = null;
}

const bin = atob(D.glb), buf = new Uint8Array(bin.length);
for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
new TH.GLTFLoader().parse(buf.buffer, "", montar, (e) => { $("carregando").textContent = "Erro ao ler o modelo 3D: " + e; });

/* ---------- destaque por clique / legenda ---------- */
let sel = null;
function selecionar(id) {
  sel = sel === id ? null : id;
  Object.values(comps).forEach((c) => c.objs.forEach((o) => {
    const fora = sel && c.id !== sel;
    o.material.transparent = !!fora; o.material.opacity = fora ? 0.1 : 1; o.material.depthWrite = !fora; o.material.needsUpdate = true;
  }));
  document.querySelectorAll(".item").forEach((b) => b.setAttribute("aria-pressed", b.dataset.id === sel));
  $("info").textContent = sel ? `${comps[sel].nome}: ${comps[sel].funcao}` : "Toque numa peça (no modelo ou na lista) para isolá-la; toque de novo para voltar.";
  $("tudo").hidden = !sel;
}
const ray = new TH.Raycaster(), pt = new TH.Vector2(); let down = null;
renderer.domElement.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; });
renderer.domElement.addEventListener("pointerup", (e) => {
  if (!down || !raiz || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
  const r = renderer.domElement.getBoundingClientRect();
  pt.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(pt, camera);
  const objs = Object.values(comps).flatMap((c) => c.objs).filter((o) => o.material.opacity > 0.5);
  const h = ray.intersectObjects(objs, false)[0];
  if (h) selecionar(h.object.userData.comp); else if (sel) selecionar(sel);
});

function legenda() {
  [["ja", true], ["novo", false]].forEach(([destino, existente]) => {
    D.componentes.filter((c) => c.existente === existente).forEach((c) => {
      const b = document.createElement("button");
      b.className = "item"; b.dataset.id = c.id; b.type = "button"; b.setAttribute("aria-pressed", "false");
      b.innerHTML = `<i style="background:${c.cor}"></i><span><b>${c.nome}</b><small>${c.funcao}</small></span>`;
      b.onclick = () => selecionar(c.id);
      $(destino).appendChild(b);
    });
  });
}
legenda();
document.querySelectorAll("[data-vista]").forEach((b) => (b.onclick = () => vista(b.dataset.vista)));
$("tudo").onclick = () => selecionar(sel);

/* ---------- simulação: tela e-ink + LED/PIR ---------- */
const CENARIOS = { agora: () => Date.now(), manha: () => new Date(2026, 10, 16, 7, 30).getTime(), tarde: () => new Date(2026, 10, 16, 17, 30).getTime(), domingo: () => new Date(2026, 10, 15, 11, 0).getTime() };
let sim = iniciar(CENARIOS.agora()), vel = 10, flash = null, mostrada = null, ultimoRefresh = -1e9, ledAte = 0;
const hhmm = (t) => new Date(t).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
const chave = (l, h) => h + l.map((x) => x.rotulo).join("|");
$("cenario").onchange = (e) => { sim = iniciar(CENARIOS[e.target.value]()); mostrada = null; };
document.querySelectorAll("[data-vel]").forEach((b) => (b.onclick = () => { vel = +b.dataset.vel; document.querySelectorAll("[data-vel]").forEach((x) => x.setAttribute("aria-pressed", x === b)); }));
$("pir").onclick = () => { ledAte = performance.now() + 30000; };
const estado = (modo) => ({ modo, ponto: "R. Cardoso de Almeida, nº 414", hora: hhmm(sim.t), linhas: mostrada ? mostrada.linhas : linhasTela(sim), vel });

function tela(agora) {
  const l = linhasTela(sim), k = chave(l, hhmm(sim.t));
  if (!flash && (!mostrada || (k !== mostrada.k && agora - ultimoRefresh > 1500))) {
    if (!mostrada) { mostrada = { k, linhas: l }; desenharTela(texTela, estado("normal")); telaTex.needsUpdate = true; ultimoRefresh = agora; }
    else flash = agora;
  }
  if (flash) { // refresh de e-ink: preto, branco, conteúdo novo
    const t = agora - flash, modo = t < 140 ? "preto" : t < 280 ? "branco" : "normal";
    if (modo === "normal") { mostrada = { k, linhas: l }; flash = null; ultimoRefresh = agora; }
    desenharTela(texTela, estado(modo)); telaTex.needsUpdate = true;
  }
}

let ant = performance.now();
function frame(agora) {
  requestAnimationFrame(frame);
  const dt = Math.min(agora - ant, 250); ant = agora;
  if (raiz) {
    avancar(sim, dt * vel); tela(agora);
    const lig = agora < ledAte;
    ledMat.emissive.set(lig ? 0xffe28a : 0x000000); ledMat.emissiveIntensity = lig ? 2.5 : 0;
    $("pir-estado").textContent = lig ? `LED aceso por mais ${Math.ceil((ledAte - agora) / 1000)} s` : "LED apagado, PIR aguardando";
  }
  if (alvo) { camera.position.lerp(alvo.p, 0.12); controls.target.lerp(alvo.t, 0.12); if (camera.position.distanceTo(alvo.p) < 0.2) alvo = null; }
  controls.update(); renderer.render(scene, camera);
}
function redim() { const e = renderer.domElement.parentElement, ww = e.clientWidth, hh = e.clientHeight; renderer.setSize(ww, hh, false); camera.aspect = ww / hh; camera.updateProjectionMatrix(); }
new ResizeObserver(redim).observe(renderer.domElement.parentElement); redim();
requestAnimationFrame(frame);
