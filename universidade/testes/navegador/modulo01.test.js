'use strict';
// M01.U02 a M01.U08 no navegador (24/12/2026): a unidade seguinte abre quando a anterior termina, e cada uma se percorre
// inteira no celular, sem internet, sem erro e sem dar domínio sozinha. Só dados fictícios.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const { servidor, FICTICIOS } = require('./apoio');

const UNIDADES = fs.readdirSync(path.join(__dirname, '../../conteudo/percursos')).filter(f => /^M01\.U0[2-8]\.js$/.test(f)).map(f => f.slice(0, 7)).sort();
const copia = x => JSON.parse(JSON.stringify(x));
const estado = p => p.evaluate(() => JSON.parse(localStorage.getItem('up_universidade_v1')));

// Marca como feitas todas as etapas das unidades anteriores a "ate" (registro fictício).
async function comApp(ate, corpo) {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const p = await nav.newPage({ viewport: { width: 390, height: 844 } }), erros = [], externos = [];
    p.setDefaultTimeout(7000);
    p.on('pageerror', e => erros.push(e.message));
    p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) erros.push(m.text()); });
    await p.route('**/*', r => r.request().url().startsWith(srv.url) ? r.continue() : (externos.push(r.request().url()), r.abort()));
    await p.addInitScript(ini => { if (sessionStorage.getItem('ok')) return; sessionStorage.setItem('ok', '1'); for (const [k, v] of Object.entries(ini)) localStorage.setItem(k, JSON.stringify(v)); }, copia(FICTICIOS));
    await p.goto(srv.url + '#estudar'); await p.waitForFunction(() => window.__universidade);
    await p.evaluate(ate => {
      const U = window.__universidade, S = U.S; S.percursoPiloto = S.percursoPiloto || {};
      S.percursoPiloto['M01.U00@v3'] = { passos: { 'diagnostico': { feito: '2000-01-01' } } };
      for (const q of window.UP_PERCURSOS) if (q.codigo < ate) S.percursoPiloto[`${q.codigo}@v${q.versao}`] = { passos: Object.fromEntries(q.passos.map(s => [s.id, { feito: '2000-01-01' }])) };
      U.irPara('percurso');
    }, ate);
    await corpo(p);
    assert.deepEqual(erros, []); assert.deepEqual(externos, []);
  } finally { await nav?.close(); await srv.fechar(); }
}

test('Módulo 1: a unidade seguinte fica travada até a anterior terminar e abre sozinha depois; a ativa oficial não muda', () => comApp('M01.U01', async p => {
  assert.match(await p.textContent('.up-hero'), /M01\.U01/);
  assert.equal(await p.locator('.pc-travada').count(), UNIDADES.length);
  assert.equal(await p.locator('.tl-nos:not(.dg-no)').count(), 1, 'só a trilha da unidade em estudo aparece');
  assert.match(await p.locator('.pc-travada').first().textContent(), /M01\.U02.*Abre quando você terminar a M01\.U01/s);
  await p.evaluate(() => { const U = window.__universidade, q = window.UP_PERCURSOS[0]; U.S.percursoPiloto[`${q.codigo}@v${q.versao}`] = { passos: Object.fromEntries(q.passos.map(s => [s.id, { feito: '2000-01-01' }])) }; U.irPara('percurso'); });
  assert.match(await p.textContent('.up-hero'), /M01\.U02[\s\S]*Etapa 1 de 7/);
  assert.equal(await p.locator('.pc-travada').count(), UNIDADES.length - 1);
  assert.equal(await p.locator('.pc-anterior').count(), 1, 'a unidade 1 continua ali, para rever');
  assert.notEqual((await estado(p)).trilhaAtiva, 'M01.U02');
}));

for (const cod of UNIDADES) test(`${cod} inteira no celular: palpite, pista, escrita, exemplo depois da resposta, revisões; domínio continua NA`, () => comApp(cod, async p => {
  const u = await p.evaluate(c => JSON.parse(JSON.stringify(window.UP_PERCURSOS.find(x => x.codigo === c))), cod);
  assert.match(await p.textContent('.up-hero'), new RegExp(cod.replace('.', '\\.') + '[\\s\\S]*Etapa 1 de 7'));
  await p.click('[data-es="pc-continuar"]');
  let errou = false;
  for (const s of u.passos) {
    assert.equal(await p.getAttribute('.pc-passo', 'data-passo'), s.id);
    if (s.tipo === 'avaliacao') { assert.match(await p.inputValue('.pc-resumo'), /FICTICIO-RESP/); break; }
    const escolher = async it => {
      const ops = it.opcoes || s.opcoes, sel = k => `[data-es="pc-escolher"][data-v="${s.id}:${it.id}"][data-o="${k}"]`;
      if (!errou && it.dica) { errou = true; await p.click(sel(ops.find(o => o[0] !== it.certo)[0])); assert.ok((await p.textContent('#main-content')).includes(it.dica), "a pista aparece depois do erro"); }
      await p.click(sel(it.certo || ops[0][0]));
    };
    const escrever = async c => {
      if (c.opcional) return;
      if (c.exemplo) assert.ok(!(await p.textContent('#main-content')).includes(c.exemplo), 'o exemplo só vem depois');
      await p.fill(`#pc-c-${s.id}-${c.id}`, 'FICTICIO-RESP ' + c.id); await p.click(`[data-es="pc-guardar"][data-v="${s.id}:${c.id}"]`);
      if (c.exemplo) assert.ok((await p.textContent('#main-content')).includes(c.exemplo));
    };
    for (const it of (s.itens || []).filter(x => !x.depois)) await escolher(it);
    for (const it of (s.itens || []).filter(x => x.depois)) await escolher(it);
    for (const [i, b] of (s.blocos || []).entries()) {
      for (const it of b.itens || []) await escolher(it);
      for (const c of b.campos || []) await escrever(c);
      if (i < s.blocos.length - 1) await p.click(`[data-es="pc-bloco"][data-v="${s.id}"]`);
    }
    for (const c of (s.campos || []).concat(s.camposDepois || [])) await escrever(c);
    assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'sem corte lateral em ' + s.id);
    await p.click('[data-es="pc-feito"]');
  }
  const r = (await estado(p)).percursoPiloto[`${cod}@v${u.versao}`];
  assert.deepEqual(r.aval, {}, 'estudar não dá domínio'); assert.equal((await estado(p)).percurso?.[cod], undefined);
}));

test('Correção digitada e ainda não guardada continua no campo ao abrir uma dica; a guardada não volta como rascunho', () => comApp('M01.U02', async p => {
  await p.evaluate(() => { const U = window.__universidade, u = window.UP_PERCURSOS.find(x => x.codigo === 'M01.U02'), r = U.S.percursoPiloto['M01.U02@v' + u.versao] = { passos: {}, respostas: {} };
    const i = u.passos.findIndex(s => s.id === 'u02-sintese'); u.passos.slice(0, i).forEach(s => { r.passos[s.id] = { feito: '2000-01-01' }; });
    for (const c of u.passos[i].campos) r.respostas[`u02-sintese:${c.id}`] = { original: { texto: 'FICTICIO original', em: '2000-01-01T12:00:00Z' } };
    U.S.pcUn = 'M01.U02'; U.S.pcPasso = 'u02-sintese'; U.irPara('percurso'); });
  if (!await p.locator('[data-es="pc-pista"]').count()) await p.click('[data-p="u02-sintese"]');
  const id = await p.locator('textarea[id^="pc-c-u02-sintese-"]:not([data-es])').first().getAttribute('id'), campo = p.locator('#' + id);
  await campo.evaluate(n => { n.closest('details').open = true; });
  await campo.fill('FICTICIO correção em andamento');
  await p.click('[data-es="pc-pista"]');
  assert.equal(await campo.inputValue(), 'FICTICIO correção em andamento');
  assert.ok(await campo.isVisible(), 'o campo continua aberto');
  await p.locator(`[data-es="pc-corrigir"][data-v="u02-sintese:${id.slice('pc-c-u02-sintese-'.length)}"]`).click();
  assert.ok(!await campo.isVisible(), 'depois de guardar, o campo fecha');
  assert.match(await p.textContent('#main-content'), /Correções \(1\)/);
}));
