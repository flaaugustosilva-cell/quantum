'use strict';
// Duas janelas do App no mesmo aparelho: a atrasada não pode apagar o que foi feito na outra. Dados fictícios.
const test = require('node:test');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { servidor, FICTICIOS } = require('./apoio');

const KEY = 'up_universidade_v1';
const aviso = p => p.locator('.up-aviso[data-tipo="outra_janela"]');
const xp = p => p.evaluate(k => JSON.parse(localStorage.getItem(k)).xp, KEY);
// Muda os estudos e grava pelo mesmo caminho das áreas do App.
const estudar = (p, valor) => p.evaluate(([k, v]) => { const S = window.__universidade.S; S.xp = v; return window.UPNucleo.gravar(k, S); }, [KEY, valor]);

async function com(fn) {
  const srv = await servidor(), nav = await chromium.launch();
  try {
    const ctx = await nav.newContext({ viewport: { width: 360, height: 740 } });
    await ctx.route('**/*', r => r.request().url().startsWith(srv.url) ? r.continue() : r.abort());
    const semente = await ctx.newPage();
    await semente.goto(srv.url + 'manifest.webmanifest');
    await semente.evaluate(ini => { for (const [k, v] of Object.entries(ini)) localStorage.setItem(k, JSON.stringify(v)); }, FICTICIOS);
    await semente.close();
    const abrir = async () => { const p = await ctx.newPage(); await p.goto(srv.url + '#estudar'); await p.waitForFunction(() => !!window.__universidade); return p; };
    await fn(abrir);
  } finally { await nav.close(); await srv.fechar(); }
}

test('a janela atrasada para de salvar, avisa e volta ao normal ao recarregar', () => com(async abrir => {
  const a = await abrir(), b = await abrir();
  assert.equal(await estudar(b, 4321), true, 'a janela aberta por último continua salvando');
  await aviso(a).waitFor();
  assert.equal(await estudar(a, 1), false);
  assert.equal(await xp(a), 4321);
  assert.equal(await aviso(b).count(), 0);

  // A janela atrasada também não mexe na conta nem envia nada à ponte.
  assert.deepEqual(await a.evaluate(async () => {
    let pedidos = 0; window.UPPonte = { configurada: () => true, cofre: async () => { pedidos++; throw new Error('sem rede'); } };
    return [await window.UPConta.sincronizar(), pedidos];
  }), [{ estado: 'parada' }, 0]);
  await a.evaluate(() => { const b = document.createElement('div'); b.id = 'up-conta'; b.innerHTML = '<button data-conta="criar">x</button>'; document.body.appendChild(b); b.firstChild.click(); });
  await a.locator('#up-conta', { hasText: 'desatualizada' }).first().waitFor({ state: 'attached' });
  assert.equal(await a.evaluate(() => localStorage.getItem('up_conta_v1')), null);

  // Fechou o aviso e continuou mexendo: o aviso volta.
  await aviso(a).getByRole('button', { name: 'Fechar' }).click();
  assert.equal(await aviso(a).count(), 0);
  await estudar(a, 2);
  await aviso(a).waitFor();

  await Promise.all([a.waitForNavigation(), aviso(a).getByRole('button', { name: 'Recarregar' }).click()]);
  await a.waitForFunction(() => !!window.__universidade);
  assert.equal(await a.evaluate(() => window.__universidade.S.xp), 4321);
  assert.equal(await estudar(a, 5000), true);
  assert.equal(await xp(a), 5000);
}));

test('uma janela só nunca vê o aviso', () => com(async abrir => {
  const a = await abrir();
  for (const v of [10, 20, 30]) assert.equal(await estudar(a, v), true);
  await a.reload(); await a.waitForFunction(() => !!window.__universidade);
  assert.equal(await estudar(a, 40), true);
  assert.equal(await aviso(a).count(), 0);
}));
