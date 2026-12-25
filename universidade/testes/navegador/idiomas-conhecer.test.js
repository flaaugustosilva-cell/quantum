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
