'use strict';
// 25/12/2026: melhorias vindas da pesquisa. Idiomas: aquecimento, vozes variadas, revisão misturada e aviso no fim da lição.
// Universidade: aquecimento opcional e "Como aprender melhor". Só dados fictícios.
const test = require('node:test');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { servidor, abrirMais } = require('./apoio');

async function com(fazer, { idiomas = true, vozes = null } = {}) {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const p = await nav.newPage({ viewport: { width: 360, height: 740 } });
    p.setDefaultTimeout(8000);
    const erros = []; p.on('pageerror', e => erros.push(e.message));
    await p.route('**/*', r => r.request().url().startsWith(srv.url) ? r.continue() : r.abort());
    if (vozes) await p.addInitScript(lista => {
      window.__falas = [];
      class U { constructor(t) { this.text = t; } }
      Object.defineProperty(window, 'SpeechSynthesisUtterance', { value: U });
      Object.defineProperty(window, 'speechSynthesis', { value: { speaking: false, getVoices: () => lista, cancel() {},
        speak(u) { window.__falas.push(u.voice && u.voice.name); if (u.onstart) u.onstart(); } } });
    }, vozes);
    await p.goto(srv.url + '#estudar'); await p.waitForFunction(() => window.__universidade);
    if (idiomas) await p.click('#mode-switch [data-mode="idiomas"]');
    await fazer(p);
    assert.deepEqual(erros, []);
  } finally { await nav?.close(); await srv.fechar(); }
}
const cabe = async p => assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'cabe em 360 px');

for (const lingua of ['en', 'zh']) {
  test(`${lingua}: a lição nova começa lembrando palavras de lições anteriores; a primeira e a repetida não`, () => com(async p => {
    await p.click(`[data-up-lang="${lingua}"]`);
    const r = await p.evaluate(l => {
      const t = window.__trilha, T = window.__trilingua, [a, b] = t.unidades()[0].licoes, tipos = x => t.montarLicao(x.key).filter(e => e.aquecer);
      const primeira = tipos(a).length;
      t.P[l].feitas[a.key] = { vezes: 1, data: '2000-01-01' };
      const vencida = a.ids[a.ids.length - 1];
      T.state.srs[`${vencida}:${l}`] = { int: 3, ef: 2.5, reps: 2, due: 1, last: 1 };
      const lista = t.montarLicao(b.key), aq = lista.filter(e => e.aquecer);
      const saida = { primeira, n: aq.length, comeco: lista.slice(0, aq.length).every(e => e.aquecer), depois: lista[aq.length].tipo, primeiro: aq[0].item === vencida,
        tipos: [...new Set(aq.map(e => e.tipo))], antigas: aq.every(e => a.ids.includes(e.item) && !b.ids.includes(e.item)) };
      t.P[l].feitas[b.key] = { vezes: 1, data: '2000-01-02' }; saida.repetida = tipos(b).length;
      return saida;
    }, lingua);
    assert.deepEqual(r, { primeira: 0, n: r.n, comeco: true, depois: 'conhecer', primeiro: true, tipos: [lingua === 'en' ? 'digitar' : 'reverso'], antigas: true, repetida: 0 });
    assert.ok(r.n >= 1 && r.n <= 3);
  }));
}

test('aquecimento: só a palavra vencida muda a agenda, e uma vez; o fim da lição convida a voltar outro dia', () => com(async p => {
  await p.click('[data-up-lang="en"]');
  const ids = await p.evaluate(() => {
    const t = window.__trilha, T = window.__trilingua, a = t.unidades()[0].licoes[0];
    t.P.en.feitas[a.key] = { vezes: 1, data: '2000-01-01' };
    T.state.srs[`${a.ids[0]}:en`] = { int: 3, ef: 2.5, reps: 2, due: 1, last: 1 }; t.render(); return a.ids;
  });
  await p.click('.tl-no.atual');
  assert.match(await p.locator('.tl-rep').innerText(), /aquecimento/i);
  await cabe(p);
  const srs = () => p.evaluate(() => JSON.parse(JSON.stringify(window.__trilingua.state.srs)));
  const responder = async certo => {
    const certa = await p.evaluate(() => { const s = window.__trilha.sessao; return s.ex[s.i].certa; });
    await p.fill('#tl-in', certo ? certa : 'zzzz'); await p.click('[data-tl="verificar"]');
  };
  await responder(true);
  const um = await srs();
  assert.deepEqual(Object.keys(um), [`${ids[0]}:en`]); assert.ok(um[`${ids[0]}:en`].due > Date.now());
  await p.click('[data-tl="continuar"]'); await responder(false);
  assert.deepEqual(await srs(), um, 'palavra fora da agenda não entra nela pelo aquecimento');
  await p.evaluate(() => { const s = window.__trilha.sessao; s.i = s.ex.length - 1; });
  await p.click('[data-tl="continuar"]');
  assert.match(await p.locator('.tl-fim').innerText(), /Volte amanhã/);
}));

test('ouvir: a voz muda entre perguntas, a mesma pergunta mantém a voz, e só entram vozes do aparelho no idioma certo', () => com(async p => {
  const falas = async fn => p.evaluate(async f => { window.__falas.length = 0; new Function('T', f)(window.__trilingua); return window.__falas.slice(); }, fn);
  const zh = await falas('for (let i = 0; i < 12; i++) T.speakText("你好", "zh", 1, i);');
  assert.deepEqual([...new Set(zh)].sort(), ['China 1', 'China 2']);
  const en = await falas('for (let i = 0; i < 12; i++) T.speakText("hello", "en", 1, i);');
  assert.deepEqual([...new Set(en)].sort(), ['EUA', 'Reino Unido']);
  assert.deepEqual(await falas('T.speakText("hello", "en", 1, 7); T.speakText("hello", "en", 0.6, 7);').then(x => x[0] === x[1]), true);
  assert.deepEqual([...new Set(await falas('for (let i = 0; i < 6; i++) T.speakText("hello", "en", 1);'))], ['EUA'], 'sem sorteio, a voz de sempre');
  await p.click('[data-up-lang="en"]');
  const licao = await p.evaluate(async () => {
    const t = window.__trilha; document.querySelector('.tl-no.atual').click();
    const s = t.sessao; s.i = s.ex.findIndex(e => e.tipo === 'escuta'); t.render(); window.__falas.length = 0;
    document.querySelector('[data-tl="som"]').click(); document.querySelector('[data-tl="som-lento"]').click(); return window.__falas.slice();
  });
  assert.equal(licao.length, 2); assert.equal(licao[0], licao[1]);
}, { vozes: [{ name: 'EUA', lang: 'en-US', localService: true }, { name: 'Reino Unido', lang: 'en-GB', localService: true }, { name: 'Zarvox', lang: 'en-US', localService: true },
  { name: 'Nuvem', lang: 'en-US', localService: false }, { name: 'China 1', lang: 'zh-CN', localService: true }, { name: 'China 2', lang: 'zh_CN', localService: true }, { name: 'Taiwan', lang: 'zh-TW', localService: true }] }));

test('Revisar: mistura cartões vencidos de todas as aulas, até 20 por vez, e oferece o resto', () => com(async p => {
  await p.click('[data-up-lang="en"]');
  const r = await p.evaluate(() => {
    const T = window.__trilingua;
    for (let i = 0; i < 10; i++) { T.VOCAB['ficticia' + i] = { pt: 'fictícia ' + i, en: 'fake' + i, zh: '假', pinyin: 'jiǎ' }; T.LESSONS[T.LESSONS.length - 1].vocab.push('ficticia' + i); }
    const aulas = T.LESSONS.map(l => T.lessonById(l.id).vocab), ativa = new Set(T.getActiveLesson().vocab);
    const ids = [...new Set(aulas.flat())].filter(id => T.VOCAB[id] && T.VOCAB[id].en).slice(-25);
    ids.forEach((id, i) => { T.state.srs[`${id}:en`] = { int: 1, ef: 2.5, reps: 1, due: 1000 + i, last: 1 }; });
    T.state.activeTab = 'vocab'; window.__revisar.reiniciar(); window.__revisar.render();
    const f = window.__revisar.sessao.fila.map(c => c.id);
    return { total: ids.length, n: f.length, atrasados: ids.slice(0, 20).every(id => f.includes(id)), fora: f.filter(id => !ativa.has(id)).length, ordem: f.join() !== ids.slice(0, 20).join() };
  });
  assert.equal(r.total, 25); assert.equal(r.n, 20); assert.ok(r.atrasados && r.fora > 0 && r.ordem, JSON.stringify(r));
  for (let i = 0; i < 20; i++) {
    if (await p.locator('#rv-in').count()) { await p.fill('#rv-in', 'x'); await p.click('[data-rv="conferir"]'); } else await p.click('[data-rv="mostrar"]');
    await p.click('[data-rv="nota"][data-v="4"]');
  }
  await cabe(p);
  await p.getByRole('button', { name: 'Revisar mais (5 para hoje)' }).click();
  assert.equal(await p.evaluate(() => window.__revisar.sessao.fila.filter(c => !c.novo).length), 5);
}));

test('Universidade: o aquecimento só usa unidades terminadas, não grava nada e não trava etapa', () => com(async p => {
  assert.equal(await p.locator('.pc-aquecer').count(), 0, 'sem unidade terminada não aparece');
  await p.evaluate(() => {
    const U = window.__universidade, S = U.S; S.percursoPiloto = { 'M01.U00@v3': { passos: { diagnostico: { feito: '2000-01-01' } } } };
    for (const q of window.UP_PERCURSOS) if (q.codigo < 'M01.U03') S.percursoPiloto[`${q.codigo}@v${q.versao}`] = { passos: Object.fromEntries(q.passos.map(s => [s.id, { feito: '2000-01-01' }])) };
    U.irPara('percurso');
  });
  const c = p.locator('.pc-aquecer'); await c.locator('summary').click();
  assert.deepEqual((await c.locator('.pc-class>small').allInnerTexts()).sort(), ['M01.U01', 'M01.U02']);
  const antes = await p.evaluate(() => JSON.stringify(window.__universidade.S));
  await cabe(p);
  for (let i = 0; i < 2; i++) for (let j = 0; j < 3; j++) { const b = c.locator('.pc-item').nth(i).locator('button').nth(j); if (await b.isEnabled()) await b.click(); }
  assert.equal(await c.locator('.pc-volta').count(), 2);
  assert.equal(await p.evaluate(() => JSON.stringify(window.__universidade.S)), antes, 'nada vai para o registro');
  const textos = await c.locator('.pc-item>p').allInnerTexts();
  await c.getByRole('button', { name: 'Outras duas' }).click();
  const novos = await c.locator('.pc-item>p').allInnerTexts();
  assert.equal(novos.length, 2); assert.ok(novos.every(t => !textos.includes(t)));
}, { idiomas: false }));

test('Universidade: "Como aprender melhor" fica em Mais, com fontes', () => com(async p => {
  await abrirMais(p);
  const d = p.locator('.up-aprender'); await d.locator('summary').click();
  assert.equal(await d.locator('section').count(), await p.evaluate(() => window.UP_COMO_APRENDER.dicas.length));
  assert.ok(await d.locator('a[href^="https://"]').count() >= 7);
  await cabe(p);
}, { idiomas: false }));
