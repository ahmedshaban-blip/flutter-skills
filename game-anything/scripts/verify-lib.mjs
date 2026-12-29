// verify-lib.mjs - helpers for verify.mjs: argument parsing, a static file server, a build
// digest, Playwright resolution, expectation matching and a page fingerprint.
import http from 'node:http';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';

export const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', mjs: 'text/javascript; charset=utf-8', css: 'text/css; charset=utf-8', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', ico: 'image/x-icon', wasm: 'application/wasm', mp3: 'audio/mpeg', ogg: 'audio/ogg', wav: 'audio/wav', mp4: 'video/mp4', webm: 'video/webm', woff2: 'font/woff2', ttf: 'font/ttf', glb: 'model/gltf-binary' };

// Text plus a sampled canvas hash: enough to tell "the screen changed" from "nothing happened".
export const FINGERPRINT = `(() => { const t = document.body ? document.body.innerText.replace(/\\s+/g, ' ').trim() : ''; let p = 0; const c = document.querySelector('canvas'); if (c) { try { const x = c.getContext('2d'); if (x) { const d = x.getImageData(0, 0, c.width, c.height).data; for (let i = 0; i < d.length; i += 997) p = (p * 31 + d[i]) | 0; } } catch { p = -1; } } return [t.length, t.slice(0, 160), p, document.querySelectorAll('*').length].join('|'); })()`;

export const sha = (buffer) => crypto.createHash('sha256').update(buffer).digest('hex');
export const short = (text) => sha(String(text)).slice(0, 8);
export const oneLine = (error) => String(error?.message || error).split('\n')[0];

export function parseArgs(argv) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (!arg.startsWith('--')) { out._.push(arg); continue; }
    if (arg === '--json' || arg === '--headed') { out[arg.slice(2)] = true; continue; }
    if (argv[i + 1] === undefined) throw new Error(`Missing value for ${arg}`);
    out[arg.slice(2)] = argv[i + 1]; i += 1;
  }
  return out;
}

export async function digestOf(root) {
  const files = [];
  const walk = async (dir) => {
    for (const entry of await fsp.readdir(dir, { withFileTypes: true })) {
      if (['node_modules', '.git', 'qa'].includes(entry.name)) continue;
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) await walk(full); else if (entry.isFile()) files.push(full);
    }
  };
  await walk(root);
  const hash = crypto.createHash('sha256');
  let bytes = 0;
  for (const file of files.sort()) {
    const data = await fsp.readFile(file);
    bytes += data.length;
    hash.update(path.relative(root, file) + '\0').update(data).update('\0');
  }
  return { digest: 'sha256:' + hash.digest('hex'), files: files.length, bytes };
}

export function serve(root) {
  const server = http.createServer(async (req, res) => {
    let rel = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname);
    if (rel.endsWith('/')) rel += 'index.html';
    const full = path.join(root, path.normalize(rel).replace(/^(\.\.[/\\])+/, ''));
    if (!full.startsWith(root)) return res.writeHead(403).end('Forbidden');
    const stat = await fsp.stat(full).catch(() => null);
    if (!stat || !stat.isFile()) return res.writeHead(404).end('Not found');
    res.writeHead(200, { 'content-type': TYPES[path.extname(full).slice(1).toLowerCase()] || 'application/octet-stream', 'cache-control': 'no-store' });
    fs.createReadStream(full).pipe(res);
  });
  return new Promise((ok, no) => { server.once('error', no); server.listen(0, '127.0.0.1', () => ok(server)); });
}

export function loadPlaywright(dirs) {
  const require = createRequire(path.join(process.cwd(), 'verify.mjs'));
  for (const name of ['playwright', 'playwright-core']) {
    for (const dir of dirs) {
      try { return { name, module: require(require.resolve(name, { paths: [dir] })) }; } catch { /* try the next place */ }
    }
  }
  return null;
}

export function problems(actual, expect = {}) {
  const out = [];
  const show = (value) => JSON.stringify(value);
  if ('equals' in expect && actual !== expect.equals) out.push(`expected ${show(expect.equals)}, got ${show(actual)}`);
  if ('notEquals' in expect && actual === expect.notEquals) out.push(`expected anything but ${show(expect.notEquals)}`);
  if ('includes' in expect && !String(actual ?? '').includes(String(expect.includes))) out.push(`expected to include ${show(expect.includes)}, got ${show(actual)}`);
  if ('matches' in expect && !new RegExp(expect.matches).test(String(actual ?? ''))) out.push(`expected /${expect.matches}/, got ${show(actual)}`);
  if ('truthy' in expect && Boolean(actual) !== Boolean(expect.truthy)) out.push(`expected ${expect.truthy ? 'truthy' : 'falsy'}, got ${show(actual)}`);
  const compare = { gt: (a, b) => a > b, gte: (a, b) => a >= b, lt: (a, b) => a < b, lte: (a, b) => a <= b };
  for (const [op, fn] of Object.entries(compare)) if (op in expect && !fn(Number(actual), Number(expect[op]))) out.push(`expected ${op} ${expect[op]}, got ${show(actual)}`);
  return out;
}
