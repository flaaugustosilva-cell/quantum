'use strict';
// 22/12/2026: o app sem internet, com o service worker de verdade (funciona em 127.0.0.1 sem https).
// O servidor é derrubado de propósito; nada é simulado dentro do navegador. Só dados fictícios.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const http = require('node:http');
const { execFileSync } = require('node:child_process');
const { chromium } = require('playwright');
const { servidor, FICTICIOS, MARCAS, RAIZ } = require('./apoio');

const PYTHON = process.platform === 'win32' ? 'python' : 'python3';

// Servidor na frente do outro, com defeito escolhido: ok, fora (queda), mudo (sinal fraco), erro (503).
async function rede(raiz) {
  const real = await servidor(raiz);
  const r = { modo: 'ok', falta: '', pedidos: [] };
  const s = http.createServer((req, res) => {
    r.pedidos.push(req.url);
    if (r.modo === 'fora') return req.socket.destroy();
    if (r.modo === 'mudo') return;
    if (r.modo === 'erro' || (r.falta && req.url.includes(r.falta))) { res.writeHead(503); return res.end('fora do ar'); }
    http.get(real.url.slice(0, -1) + req.url, x => { res.writeHead(x.statusCode, x.headers); x.pipe(res); });
  });
  await new Promise(ok => s.listen(0, '127.0.0.1', ok));
  r.url = `http://127.0.0.1:${s.address().port}/`;
  r.fechar = async () => { s.closeAllConnections(); await new Promise(ok => s.close(ok)); await real.fechar(); };
  return r;
}
function copiaDoApp() {
  const pasta = fs.mkdtempSync(path.join(os.tmpdir(), 'up-sem-internet-'));
  for (const n of ['app', 'conteudo', 'caderno', 'vendor', 'fonte', 'index.html', 'sw.js', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'])
    if (fs.existsSync(path.join(RAIZ, n))) fs.cpSync(path.join(RAIZ, n), path.join(pasta, n), { recursive: true });
  return pasta;
}
// Publica uma versão nova na cópia: a página e o script mudam juntos, como numa publicação de verdade.
function publicar(pasta, n) {
  fs.appendFileSync(path.join(pasta, 'app', 'acesso.js'), `\nwindow.__versaoScript = ${n};\n`);
  const base = path.join(pasta, 'fonte', 'idiomas-base.html');
  fs.writeFileSync(base, fs.readFileSync(base, 'utf8').replace(/<body[^>]*>/, m => m.replace(/ data-versao="\d+"/, '').replace('<body', `<body data-versao="${n}"`)));
  execFileSync(PYTHON, [path.join(pasta, 'fonte', 'build_app.py')], { stdio: 'pipe' });
}
const versao = p => p.evaluate(() => [Number(document.body.dataset.versao || 0), window.__versaoScript || 0]);

async function instalar(ctx, r) {
  const p = await ctx.newPage();
  p.setDefaultTimeout(9000);
  p.erros = [];
  p.on('pageerror', e => p.erros.push(e.message));
  await p.goto(r.url);
  await p.evaluate(d => { for (const [k, v] of Object.entries(d)) localStorage.setItem(k, JSON.stringify(v)); }, FICTICIOS);
  await registrar(p);
  await p.reload();
  return p;
}
// O app só registra em https; aqui o teste faz o mesmo registro e espera a versão nova assumir.
const registrar = p => p.evaluate(async () => {
  const reg = await navigator.serviceWorker.register('./sw.js');
  await reg.update().catch(() => {});
  const novo = reg.installing || reg.waiting;
  if (novo) await new Promise(ok => novo.addEventListener('statechange', () => { if (['activated', 'redundant'].includes(novo.state)) ok(); }));
  await navigator.serviceWorker.ready;
  if (!navigator.serviceWorker.controller) await new Promise(ok => navigator.serviceWorker.addEventListener('controllerchange', ok, { once: true }));
});
async function preservados(p) {
  for (const [k, ok] of Object.entries(MARCAS)) assert.ok(await p.evaluate(([k2, f]) => (new Function('o', 'return (' + f + ')(o)'))(JSON.parse(localStorage.getItem(k2))), [k, ok.toString()]), 'registro preservado: ' + k);
}
async function com(f, { copia = false } = {}) {
  const pasta = copia ? copiaDoApp() : RAIZ;
  if (copia) publicar(pasta, 1);
  const r = await rede(pasta), nav = await chromium.launch();
  try {
    const ctx = await nav.newContext({ viewport: { width: 390, height: 844 } });
    await f({ ctx, r, pasta });
  } finally { await nav.close(); await r.fechar(); if (copia) fs.rmSync(pasta, { recursive: true, force: true }); }
}

test('sem internet: abre, estuda, guarda, treina mandarim, lê o caderno, fecha e reabre com tudo salvo', () => com(async ({ ctx, r }) => {
  let p = await instalar(ctx, r);
  r.modo = 'fora'; await ctx.setOffline(true);
  await p.reload();
  await p.click('.up-hero button');
  await p.fill('#pc-c-u01-diagnostico-vejo', 'FICTICIO: resposta escrita sem internet');
  await p.click('[data-es="pc-guardar"][data-v="u01-diagnostico:vejo"]');
  await p.click('#mode-switch [data-mode="idiomas"]');
  await p.click('[data-up-lang="zh"]');
  await p.locator('main button', { hasText: 'Como escrever' }).first().click();
  await p.waitForSelector('.ec-char svg path', { state: 'attached' }); // os traços vieram da cópia guardada
  const caderno = await ctx.newPage();
  await caderno.goto(r.url + 'caderno/');
  assert.match(await caderno.title(), /[Cc]aderno/);
  assert.ok(await caderno.evaluate(() => [...document.images].every(i => i.complete && i.naturalWidth > 0)), 'mapas do caderno');
  await caderno.close();
  assert.deepEqual(p.erros, []);
  await p.close();
  p = await ctx.newPage();
  await p.goto(r.url);
  assert.match(await p.evaluate(() => localStorage.getItem('up_universidade_v1')), /resposta escrita sem internet/);
  await preservados(p);
}));

test('sinal fraco ou servidor com erro: abre pela cópia guardada em poucos segundos', () => com(async ({ ctx, r }) => {
  const p = await instalar(ctx, r);
  for (const modo of ['mudo', 'erro']) {
    r.modo = modo;
    const t = Date.now();
    await p.goto(r.url, { waitUntil: 'domcontentloaded' });
    assert.ok(await p.locator('.up-hero button').first().isVisible(), modo);
    assert.ok(Date.now() - t < 8000, `${modo}: ${Date.now() - t} ms`);
  }
}));

test('com internet, abrir de novo só baixa a página: os outros arquivos vêm da cópia', () => com(async ({ ctx, r }) => {
  const p = await instalar(ctx, r);
  r.pedidos.length = 0;
  await p.reload({ waitUntil: 'networkidle' });
  assert.deepEqual(r.pedidos.filter(u => !/sw\.js/.test(u)), ['/']);
}));

test('versão nova: aparece ao reabrir, vale também sem internet, não perde dados nem mexe em outro site', () => com(async ({ ctx, r, pasta }) => {
  const p = await instalar(ctx, r);
  assert.deepEqual(await versao(p), [1, 1]);
  await p.evaluate(async () => { await caches.open('outro-site-v1'); await caches.open('universidade-antiga'); });
  publicar(pasta, 2);
  await p.reload();
  assert.deepEqual(await versao(p), [2, 2], 'página e script novos juntos');
  await registrar(p);
  const nomes = await p.evaluate(() => caches.keys());
  assert.equal(nomes.filter(n => n.startsWith('universidade-')).length, 1, nomes.join());
  assert.ok(nomes.includes('outro-site-v1'));
  r.modo = 'fora';
  await p.reload();
  assert.deepEqual(await versao(p), [2, 2]);
  await preservados(p);
  assert.deepEqual(p.erros, []);
}, { copia: true }));

test('atualização interrompida: sem internet volta a versão anterior inteira, sem misturar arquivos', () => com(async ({ ctx, r, pasta }) => {
  const p = await instalar(ctx, r);
  publicar(pasta, 2);
  r.falta = 'tracos.json'; // um arquivo da versão nova não chega: ela não pode ser instalada pela metade
  await p.reload();
  await registrar(p);
  r.modo = 'fora';
  await p.reload();
  assert.deepEqual(await versao(p), [1, 1]);
  await preservados(p);
}, { copia: true }));
