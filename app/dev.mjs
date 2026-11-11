// Sobe API (uvicorn) e web (Vite) juntos em dev. Só stdlib. Uso: node app/dev.mjs
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const APP = path.dirname(fileURLToPath(import.meta.url));
const BACK = path.join(APP, 'backend');
const FRONT = path.join(APP, 'frontend');
const WIN = process.platform === 'win32';
// Só dev; produção usa o segredo do Azure.
const JWT_DEV = 'zonari-dev-jwt-secret-so-local-nao-usar-em-producao-0123456789';
const PY = path.join(BACK, '.venv', WIN ? 'Scripts/python.exe' : 'bin/python');

// app/backend/.env (CHAVE=valor): ignora linhas vazias, comentários e valores vazios.
function lerEnv(arquivo) {
  if (!existsSync(arquivo)) return {};
  const vars = {};
  for (const linha of readFileSync(arquivo, 'utf8').split(/\r?\n/)) {
    const l = linha.trim();
    const i = l.indexOf('=');
    if (!l || l.startsWith('#') || i <= 0) continue;
    const valor = l.slice(i + 1).trim().replace(/^(['"])(.*)\1$/, '$2');
    if (valor) vars[l.slice(0, i).trim()] = valor;
  }
  return vars;
}

const pendencias = [];
if (!existsSync(PY)) {
  pendencias.push('Backend sem venv. Em app/backend rode:\n  python -m venv .venv\n  .venv/Scripts/python -m pip install -r requirements.txt   (Linux/macOS: .venv/bin/python)');
}
if (!existsSync(path.join(FRONT, 'node_modules'))) {
  pendencias.push('Frontend sem dependências. Em app/frontend rode:\n  npm install');
}
if (pendencias.length) {
  console.error(pendencias.join('\n\n'));
  process.exit(1);
}

// Precedência: ambiente > .env > padrões do script. Nunca logar valores.
const env = { ZONARI_AMBIENTE: 'dev', JWT_SECRET: JWT_DEV, ...lerEnv(path.join(BACK, '.env')), ...process.env };
const dbUrl = env.DATABASE_URL || '';
console.log(dbUrl.startsWith('postgresql')
  ? 'Banco: Supabase (app/backend/.env)'
  : 'Banco: SQLite local (app/backend/zonari.db)');

const api = spawn(PY, ['-m', 'uvicorn', 'zonari_api.main:app', '--reload', '--port', '8000'], {
  cwd: BACK,
  env,
  stdio: ['ignore', 'pipe', 'pipe'],
  detached: !WIN, // POSIX: grupo próprio para matar a árvore com kill(-pid)
});
const web = spawn('npm run dev -- --port 5173 --strictPort', {
  cwd: FRONT,
  shell: true, // Windows precisa de shell para npm.cmd
  stdio: ['ignore', 'pipe', 'pipe'],
  detached: !WIN,
});
const filhos = [
  { proc: api, tag: 'api' },
  { proc: web, tag: 'web' },
];

function prefixar(stream, tag, saida) {
  let resto = '';
  stream.setEncoding('utf8');
  stream.on('data', (pedaco) => {
    const linhas = (resto + pedaco).split(/\r?\n/);
    resto = linhas.pop();
    for (const l of linhas) saida.write(`[${tag}] ${l}\n`);
  });
  stream.on('end', () => { if (resto) saida.write(`[${tag}] ${resto}\n`); });
}

function matar(proc) {
  if (!proc.pid) return;
  if (WIN) spawnSync('taskkill', ['/pid', String(proc.pid), '/T', '/F'], { stdio: 'ignore' });
  else try { process.kill(-proc.pid, 'SIGTERM'); } catch { /* grupo já encerrado */ }
}

let encerrando = false;
function encerrar(codigo) {
  if (encerrando) return;
  encerrando = true;
  filhos.forEach((f) => matar(f.proc));
  process.exit(codigo);
}

for (const { proc, tag } of filhos) {
  prefixar(proc.stdout, tag, process.stdout);
  prefixar(proc.stderr, tag, process.stderr);
  proc.on('error', (e) => { console.error(`[${tag}] falha ao iniciar: ${e.message}`); encerrar(1); });
  proc.on('exit', (code) => { console.error(`[${tag}] encerrou (código ${code}); parando o outro.`); encerrar(code || 1); });
}
process.on('SIGINT', () => encerrar(0));
process.on('SIGTERM', () => encerrar(0));

console.log('App: http://localhost:5173 · API: http://localhost:8000/api/health');
