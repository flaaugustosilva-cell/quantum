'use strict';
// 22/12/2026: o app sem internet, com o service worker de verdade (funciona em 127.0.0.1 sem https).
// O servidor é derrubado de propósito; nada é simulado dentro do navegador. Só dados fictícios.
// A troca de versão fica em atualizacao.test.js.
const test = require('node:test');
const assert = require('node:assert/strict');
const http = require('node:http');
const { chromium } = require('playwright');
const { servidor, FICTICIOS, MARCAS, RAIZ } = require('./apoio');

// Servidor na frente do outro, com defeito escolhido: ok, fora (queda), mudo (sinal fraco), erro (503).
async function rede(raiz) {
  const real = await servidor(raiz);
  const r = { modo: 'ok', pedidos: [] };
  const s = http.createServer((req, res) => {
    r.pedidos.push(req.url);
    if (r.modo === 'fora') return req.socket.destroy();
    if (r.modo === 'mudo') return;
    if (r.modo === 'erro') { res.writeHead(503); return res.end('fora do ar'); }
    http.get(real.url.slice(0, -1) + req.url, x => { res.writeHead(x.statusCode, x.headers); x.pipe(res); });
  });
  await new Promise(ok => s.listen(0, '127.0.0.1', ok));
  r.url = `http://127.0.0.1:${s.address().port}/`;
  r.fechar = async () => { s.closeAllConnections(); await new Promise(ok => s.close(ok)); await real.fechar(); };
  return r;
}
async function instalar(ctx, r) {
  const p = await ctx.newPage();
  p.setDefaultTimeout(9000);
  p.erros = [];
  p.on('pageerror', e => p.erros.push(e.message));
  await p.goto(r.url + '#estudar');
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
async function com(f) {
  const r = await rede(RAIZ), nav = await chromium.launch();
  try {
    const ctx = await nav.newContext({ viewport: { width: 390, height: 844 } });
    await f({ ctx, r });
  } finally { await nav.close(); await r.fechar(); }
}

test('sem internet: abre, estuda, guarda, treina mandarim, lê o caderno, fecha e reabre com tudo salvo', () => com(async ({ ctx, r }) => {
  let p = await instalar(ctx, r);
  r.modo = 'fora'; await ctx.setOffline(true);
  await p.reload();
  await p.click('.up-hero button');
  for (let i = 0; i < 16; i++) await p.click('[data-es="dg-escolher"][data-v="nao-sei"]'); // diagnóstico do módulo
  await p.click('[data-es="dg-concluir"]'); await p.click('[data-es="dg-seguir"]'); await p.click('.up-hero button');
  await p.click('[data-es="pc-escolher"][data-v="u01-comeco:i1"][data-o="a"]');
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
  assert.match(await p.evaluate(() => localStorage.getItem('up_universidade_v1')), /"u01-comeco:i1":\{"primeira":"a"/);
  await preservados(p);
}));

test('sinal fraco ou servidor com erro: abre pela cópia guardada em poucos segundos', () => com(async ({ ctx, r }) => {
  const p = await instalar(ctx, r);
  for (const modo of ['mudo', 'erro']) {
    r.modo = modo;
    const t = Date.now();
    await p.goto('about:blank'); // endereço igual com # não recarregaria
    await p.goto(r.url + '#estudar', { waitUntil: 'domcontentloaded' });
    assert.ok(await p.locator('main .up-hero button').first().waitFor().then(() => true), modo);
    assert.ok(Date.now() - t < 8000, `${modo}: ${Date.now() - t} ms`);
  }
}));

test('com internet, abrir de novo não baixa nada: a página e os arquivos dela vêm da mesma versão guardada', () => com(async ({ ctx, r }) => {
  const p = await instalar(ctx, r);
  r.pedidos.length = 0;
  await p.reload({ waitUntil: 'networkidle' });
  assert.deepEqual(r.pedidos.filter(u => !/sw\.js/.test(u)), []);
}));
