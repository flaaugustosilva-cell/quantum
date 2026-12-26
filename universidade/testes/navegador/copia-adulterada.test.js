'use strict';
// 26/12/2026: nível, data e contagens de uma cópia recebida aparecem como texto e número, nunca como pedaço da página.
const test = require('node:test');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { servidor, FICTICIOS } = require('./apoio');
const X = n => `<i class="invasor">${n}</i>`;

test('registro adulterado não cria elementos na tela; a restauração recusa nível e data com HTML', async () => {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const p = await nav.newPage({ viewport: { width: 360, height: 740 }, serviceWorkers: 'block' });
    p.setDefaultTimeout(8000); const erros = []; p.on('console', m => m.type() === 'error' && erros.push(m.text()));
    // Nenhuma unidade publicada tem a lista de objetivos ainda; o teste acrescenta uma para ver a tela de avaliações.
    await p.route('**/conteudo/unidades/M01.U01.js*', async r => { const q = await r.fetch(); await r.fulfill({ response: q,
      body: await q.text() + "\nwindow.UP_UNIDADES_LISTA.find(u => u.codigo === 'M01.U01').objetivos = [{ id: 'o1', texto: 'Objetivo de teste' }];" }); });
    await p.goto(srv.url);
    const cod = 'M01.U01';
    const ids = ['o1'];
    const u = JSON.parse(JSON.stringify(FICTICIOS.up_universidade_v1));
    u.un[cod].aval = Object.fromEntries(ids.map(i => [i, [{ nivel: X('n'), data: `${X('a')}-${X('m')}-${X('d')}`, modalidade: X('mod'), evidencia: X('e') }]]));
    u.un[cod].conclusao = { data: X('c') + '-1-1' }; u.un[cod].proxima = X('p') + '-1-1';
    u.un[cod].revisoes[0].data = X('r') + '-1-1';
    u.contrib[cod][0].data = X('k') + '-1-1';
    for (const k of [cod + ':b1', cod + ':e1', 'misto']) u.pratica[k] = { best: X('b'), last: X('l'), date: X('t') + '-1-1' };
    const hoje = await p.evaluate(() => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); });
    u.meusMateriais[0].url = 'java\nscript:alert(1)';
    const marca = '"><i class="invasor">z</i>', marcas = await p.evaluate(m => Object.fromEntries(window.UP_RECOMENDACOES.map(x => [x.id, m])), marca);
    const reg = { ...FICTICIOS, up_universidade_v1: { ...u, unAberta: cod }, up_idiomas_v2: { ...FICTICIOS.up_idiomas_v2, xp: X('x'), streak: X('s'), lastDay: hoje },
      up_recomendacoes_v1: { marcas },
      up_trilha_v1: { ...FICTICIOS.up_trilha_v1, meta: X('g'), dia: { data: hoje, xp: X('h') } } };
    const visto = []; let textoVisto = false;
    for (const tab of ['trilha', 'caderno', 'exercicios', 'aulas', 'percurso', 'idiomas']) {
      await p.evaluate(([r, t]) => { localStorage.clear(); r.up_universidade_v1.tab = t === 'idiomas' ? 'trilha' : t; r.up_universidade_v1.mode = t === 'idiomas' ? 'idiomas' : 'estudos';
        for (const [k, v] of Object.entries(r)) localStorage.setItem(k, JSON.stringify(v)); }, [reg, tab]);
      await p.goto(srv.url + '?' + tab + '#estudar'); await p.waitForSelector('#main-content > *');
      await p.evaluate(m => { const b = document.querySelector(`#mode-switch [data-mode="${m}"]`); if (b) b.click(); }, tab === 'idiomas' ? 'idiomas' : 'estudos');
      if (tab === 'caderno') await p.evaluate(c => { const b = document.createElement('button'); b.dataset.es = 'abrir-un'; b.dataset.v = c; document.getElementById('main-content').append(b); b.click(); }, cod);
      await p.waitForTimeout(150);
      assert.equal(await p.evaluate(() => [...document.querySelectorAll('a')].filter(a => a.protocol === 'javascript:').length), 0, 'endereço que não é página: ' + tab);
      if (tab === 'idiomas') await p.evaluate(() => { const d = document.createElement('div'); d.innerHTML = ['en', 'zh', 'libras'].map(l => window.__recom.blocoLista(l, false)).join(''); document.body.append(d); });
      visto.push([tab, await p.locator('.invasor').count()]);
      if (tab === 'caderno') textoVisto = /&lt;i class="invasor"&gt;n&lt;/.test(await p.locator('#main-content').innerHTML());
    }
    assert.deepEqual(erros.filter(e => /TypeError/.test(e)), []);
    assert.deepEqual(visto.filter(v => v[1]), []);
    assert.ok(textoVisto, 'o nível adulterado aparece como texto');
    assert.ok((await p.evaluate(v => window.UPBackup.validarRegistro('up_recomendacoes_v1', v), { marcas })).length);
    const r = await p.evaluate(v => ['up_universidade_v1'].flatMap(k => window.UPBackup.validarRegistro(k, v)), u);
    assert.ok(r.some(m => /nível ou data inválidos/.test(m)));
    assert.deepEqual(await p.evaluate(v => window.UPBackup.validarRegistro('up_universidade_v1', v), FICTICIOS.up_universidade_v1), []);
  } finally { await nav?.close(); await srv.fechar(); }
});
