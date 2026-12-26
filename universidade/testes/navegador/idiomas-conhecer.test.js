'use strict';
// 23/12/2026 (achados E6 e A5 dos especialistas): conhecer a palavra antes de praticar e aviso certo no fim da lição.
const test = require('node:test');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { servidor } = require('./apoio');

async function com(fazer) {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const p = await nav.newPage({ viewport: { width: 360, height: 740 } });
    p.setDefaultTimeout(8000);
    const erros = []; p.on('pageerror', e => erros.push(e.message));
    await p.route('**/*', r => r.request().url().startsWith(srv.url) ? r.continue() : r.abort());
    await p.goto(srv.url + '#estudar');
    await p.click('#mode-switch [data-mode="idiomas"]');
    await fazer(p);
    assert.deepEqual(erros, []);
  } finally { await nav?.close(); await srv.fechar(); }
}
const tipos = (p, n) => p.evaluate(i => { const t = window.__trilha, x = t.unidades()[0].licoes[i]; return t.montarLicao(x.key).map(e => e.tipo); }, n);

for (const lingua of ['en', 'zh']) {
  test(`${lingua}: a lição nova começa pelas palavras, sem nota; a repetida vai direto às perguntas`, () => com(async p => {
    await p.click(`[data-up-lang="${lingua}"]`);
    const lista = await tipos(p, 0);
    assert.equal(lista[0], 'conhecer');
    assert.equal(lista.filter(t => t === 'conhecer').length, 1);
    assert.equal(lista.includes('ditado') || lista.includes('digitar'), lingua === 'en');
    await p.click('.tl-no.atual');
    const ids = await p.evaluate(() => window.__trilha.unidades()[0].licoes[0].ids);
    assert.equal(await p.locator('.tl-nova').count(), ids.length);
    assert.equal(await p.locator('.tl-nova small').count(), lingua === 'zh' ? ids.length : 0);
    assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'cabe em 360 px');
    await p.getByRole('button', { name: 'Praticar' }).click();
    assert.equal(await p.locator('.tl-nova').count(), 0);
    assert.deepEqual(await p.evaluate(l => window.__trilha.P[l].erros, lingua), {});
    await p.evaluate(l => { const t = window.__trilha; t.sair(); t.P[l].feitas[t.unidades()[0].licoes[0].key] = { vezes: 1 }; }, lingua);
    assert.equal((await tipos(p, 0)).includes('conhecer'), false);
  }));
}

test('mandarim: a escrita com tons só é pedida depois de ensinada; no inglês, sempre', () => com(async p => {
  const pede = () => p.evaluate(() => {
    const t = window.__trilha, us = t.unidades(), L = window.__trilingua.state.targetLang;
    const conta = f => Array.from({ length: 30 }, f).filter(l => l.some(e => e.tipo === 'ditado' || e.tipo === 'digitar')).length;
    const revisao = u => conta(() => t.montarLicao(u.licoes.find(x => x.tipo === 'revisao').key));
    t.P[L].erros = Object.fromEntries(us[0].palavras.slice(0, 6).map(id => [id, 1]));
    const fracos = conta(() => t.pontosFracos()); t.P[L].erros = {};
    return [revisao(us[0]), revisao(us[1]), fracos];
  });
  await p.click('[data-up-lang="zh"]');
  assert.deepEqual(await pede(), [0, 30, 0]);
  const ordem = await p.evaluate(() => { const t = window.__trilha, k = t.unidades()[1].licoes[0].key; return t.montarLicao(k).map(e => e.tipo); });
  assert.equal(ordem[0], 'conhecer');
  assert.deepEqual(ordem.slice(-5), ['regra-tons', 'copiar', 'copiar', 'ditado', 'digitar']);
  await p.evaluate(() => { const t = window.__trilha; t.P.zh.feitas[t.unidades()[1].licoes[0].key] = { vezes: 1 }; });
  assert.deepEqual(await pede(), [0, 30, 30]);
  assert.ok(!(await p.evaluate(() => { const t = window.__trilha; return t.montarLicao(t.unidades()[1].licoes[0].key).map(e => e.tipo); })).some(x => x === 'regra-tons' || x === 'copiar'));
  await p.click('[data-up-lang="en"]');
  assert.deepEqual(await pede(), [30, 30, 30]);
  assert.ok(!(await p.evaluate(() => { const t = window.__trilha; return t.montarLicao(t.unidades()[1].licoes[0].key).map(e => e.tipo); })).includes('regra-tons'));
}));

test('mandarim: a regra dos números, o treino copiando e a resposta certa', () => com(async p => {
  await p.click('[data-up-lang="zh"]');
  await p.evaluate(() => { const t = window.__trilha, us = t.unidades(); us[0].licoes.forEach(x => { t.P.zh.feitas[x.key] = { vezes: 1 }; }); t.render(); });
  await p.click('.tl-no.atual');
  const total = await p.evaluate(() => { const s = window.__trilha.sessao; s.i = s.ex.findIndex(e => e.tipo === 'regra-tons'); window.__trilha.render(); return s.ex.length; });
  assert.match(await p.locator('.tl-tons').innerText(), /mǎ\s+ma3/);
  assert.match(await p.locator('.tl-sessao').innerText(), /xìn niàn .*vira xin4 nian4/);
  assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'cabe em 360 px');
  await p.getByRole('button', { name: 'Praticar' }).click();
  const certa = await p.evaluate(() => { const s = window.__trilha.sessao; return s.ex[s.i].certa; });
  const numeros = /· (.+)\)$/.exec(certa)[1];
  assert.match(numeros, /^[a-z]+[1-4]? [a-z]+[1-4]?$/);
  await p.fill('#tl-in', numeros.replace(/\d/g, '')); await p.click('[data-tl="verificar"]');
  assert.match(await p.locator('.tl-fb.errado').innerText(), new RegExp(numeros));
  assert.deepEqual(await p.evaluate(() => [window.__trilha.P.zh.erros, window.__trilha.sessao.ex.length]), [{}, total + 1], 'treino guiado não vira ponto fraco, mas volta no fim');
  await p.click('[data-tl="continuar"]');
  const outra = await p.evaluate(() => { const s = window.__trilha.sessao; return /· (.+)\)$/.exec(s.ex[s.i].certa)[1]; });
  await p.fill('#tl-in', outra); await p.click('[data-tl="verificar"]');
  assert.equal(await p.locator('.tl-fb.certo').count(), 1);
}));

test('mandarim: a aba Revisar só pede escrita depois da lição que ensina os tons', () => com(async p => {
  const modos = () => p.evaluate(() => {
    const T = window.__trilingua, vistos = new Set(); T.state.activeTab = 'vocab';
    for (let i = 0; i < 20; i++) { window.__revisar.reiniciar(); window.__revisar.render(); window.__revisar.sessao.fila.forEach(c => vistos.add(c.modo)); }
    return [...vistos].sort();
  });
  await p.click('[data-up-lang="zh"]');
  assert.deepEqual(await modos(), ['fala', 'som']);
  await p.evaluate(() => { const t = window.__trilha; t.P.zh.feitas[t.unidades()[1].licoes[0].key] = { vezes: 1 }; });
  assert.deepEqual(await modos(), ['escrita', 'fala', 'som']);
}));

test('fim da lição: erro só de frase não promete pontos fracos; a tela de conhecer não conta como acerto', () => com(async p => {
  await p.click('[data-up-lang="en"]');
  const fim = async item => {
    await p.click('.tl-no.atual');
    await p.evaluate(it => {
      const s = window.__trilha.sessao, e = s.ex.find(x => x.tipo === 'escolha');
      Object.assign(e, { ops: [e.certa, 'errada'], item: it || e.item, falar: '' });
      s.ex = [s.ex[0], e];
    }, item);
    await p.getByRole('button', { name: 'Praticar' }).click();
    await p.locator('.tl-op', { hasText: 'errada' }).click(); await p.click('[data-tl="verificar"]'); await p.click('[data-tl="continuar"]');
    await p.locator('.tl-op').first().click(); await p.click('[data-tl="verificar"]'); await p.click('[data-tl="continuar"]');
    const texto = await p.locator('.tl-fim').innerText();
    await p.evaluate(() => { const t = window.__trilha; t.P.en.feitas = {}; t.sair(); t.render(); });
    return texto;
  };
  const frase = await fim('f:teste');
  assert.match(frase, /50%/);
  assert.match(frase, /1 erro\. Para treinar de novo, repita esta lição\./);
  assert.match(await fim(null), /1 erro\. As palavras que você errou voltam no treino de pontos fracos\./);
}));
