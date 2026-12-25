'use strict';
// 22/12/2026: regras automáticas da WCAG 2.2 AA (axe-core) nas telas principais, foco e leitura em voz alta.
// O axe acha só parte dos problemas: não substitui um teste com TalkBack no aparelho. Só dados fictícios.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { chromium } = require('playwright');
const { servidor, FICTICIOS } = require('./apoio');

const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
async function com(f, opcoes = {}) {
  const srv = await servidor(), nav = await chromium.launch();
  try {
    const p = await nav.newPage(Object.assign({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce' }, opcoes));
    p.setDefaultTimeout(7000);
    await p.route('**/*', r => r.request().url().startsWith(srv.url) ? r.continue() : r.abort());
    await p.addInitScript(d => { for (const [k, v] of Object.entries(d)) if (!localStorage.getItem(k)) localStorage.setItem(k, JSON.stringify(v)); }, FICTICIOS);
    await p.goto(srv.url + '#estudar');
    await f(p, srv);
  } finally { await nav.close(); await srv.fechar(); }
}
async function conferir(p, tela) {
  await p.evaluate(() => document.querySelectorAll('main details').forEach(d => { d.open = true; }));
  await p.evaluate(() => Promise.all([...document.images].filter(i => i.getClientRects().length).map(i => { i.loading = 'eager'; return i.decode().catch(() => {}); })));
  // Espera as transições de cor: no meio de uma, o contraste medido não é o da tela pronta.
  await p.evaluate(async () => { await new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(ok))); await Promise.allSettled(document.getAnimations().map(a => a.finished)); });
  // O botão Q é um componente à parte (app/consulta.js), com testes próprios.
  const falhas = await p.evaluate(async () => (await window.axe.run({ exclude: ['#up-q'] }, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] }))
    .violations.map(v => `${v.id} (${v.impact}): ${v.nodes.slice(0, 3).map(n => n.target.join(' ')).join(' ; ')}`));
  assert.deepEqual(falhas, [], tela);
}
// O app acerta o foco logo depois de redesenhar: espera um instante pela condição.
const focoEm = (p, padrao) => p.waitForFunction(([f, o]) => { const a = document.activeElement; return a !== document.body && new RegExp(f, o).test(a.textContent.trim()); }, [padrao.source, padrao.flags]);
const literal = t => new RegExp('^' + t.trim().replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '$');
const foco = p => p.evaluate(() => { const a = document.activeElement; return a === document.body ? 'página' : a.textContent.trim(); });

for (const colorScheme of ['light', 'dark']) test('Universidade: nenhuma falha automática de acessibilidade, nem rolagem de lado em 320 px · ' + colorScheme, () => com(async (p, srv) => {
  await p.evaluate(AXE);
  for (const [aba, sub] of [['trilha'], ['aulas'], ['percurso'], ['exercicios', 'revisar'], ['exercicios', 'praticar'], ['exercicios', 'atividades'], ['materiais']]) {
    await p.evaluate(([a, s]) => window.__universidade.irPara(a, s), [aba, sub]);
    await conferir(p, `${aba} ${sub || ''}`);
    await p.setViewportSize({ width: 320, height: 700 });
    assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'rolagem de lado: ' + aba);
    await p.setViewportSize({ width: 390, height: 844 });
  }
  await p.evaluate(() => window.__universidade.irPara('exercicios', 'revisar'));
  await p.locator('main button', { hasText: 'Mostrar resposta' }).click();
  await conferir(p, 'cartão com resposta');
  await p.goto(srv.url + 'caderno/');
  await p.evaluate(AXE);
  assert.deepEqual(await p.evaluate(async () => (await window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag22aa'] })).violations.map(v => v.id)), [], 'caderno');
}, { colorScheme }));

for (const colorScheme of ['light', 'dark']) test('Diagnóstico do módulo e começo da trilha: nenhuma falha automática · ' + colorScheme, () => com(async p => {
  await p.evaluate(AXE);
  await p.setViewportSize({ width: 320, height: 700 });
  await p.click('.up-hero button');
  await conferir(p, 'pergunta do diagnóstico');
  for (let i = 0; i < 16; i++) await p.locator('.dg-op').nth(i % 4).click();
  await conferir(p, 'fim do diagnóstico');
  await p.click('[data-es="dg-concluir"]'); await conferir(p, 'resultado do diagnóstico');
  await p.click('[data-es="dg-seguir"]'); await conferir(p, 'trilha aberta');
  await p.click('.up-hero button'); await conferir(p, 'primeira etapa');
  await p.locator('[data-es="pc-escolher"]').nth(1).click(); await conferir(p, 'resposta com retorno');
  assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
}, { colorScheme }));

for (const colorScheme of ['light', 'dark']) test('Idiomas: nenhuma falha automática nas três línguas, na lição e na escrita · ' + colorScheme, () => com(async p => {
  await p.evaluate(AXE);
  await p.click('#mode-switch [data-mode="idiomas"]');
  for (const l of ['en', 'zh', 'libras']) {
    await p.click(`[data-up-lang="${l}"]`);
    await conferir(p, l + ' trilha');
    if (l === 'libras') continue;
    for (const aba of ['vocab', 'lessons', 'trilha']) { await p.evaluate(t => window.__trilha.irTela(t), aba); await conferir(p, `${l} ${aba}`); }
    assert.equal(await p.getAttribute('#lang-nav [data-tab="trilha"]', 'aria-current'), 'page');
  }
  await p.click('[data-up-lang="zh"]');
  await p.locator('main button', { hasText: 'Como escrever' }).first().click();
  await p.waitForSelector('.ec-char svg path', { state: 'attached' });
  await conferir(p, 'escrita');
  await focoEm(p, /./); // tela desenhada em duas partes também recebe o foco
  // A regra dos tons e o treino copiando, na segunda unidade.
  await p.evaluate(() => { const t = window.__trilha; window.__escrita.fechar(); t.unidades()[0].licoes.forEach(x => { t.P.zh.feitas[x.key] = { vezes: 1 }; }); t.irTela('trilha'); });
  await p.locator('.tl-no.atual').click();
  await p.evaluate(() => { const s = window.__trilha.sessao; s.i = s.ex.findIndex(e => e.tipo === 'regra-tons'); window.__trilha.render(); });
  await conferir(p, 'regra dos tons');
  await p.click('[data-tl="continuar"]');
  await conferir(p, 'copiar com números');
}, { colorScheme }));

test('lição: o foco acompanha a tela, a palavra tem a língua certa e o resultado é falado', () => com(async p => {
  await p.evaluate(() => { let n = 7; Math.random = () => (n = n * 16807 % 2147483647) / 2147483647; }); // mesma ordem de exercícios sempre
  await p.evaluate(AXE);
  await p.click('#mode-switch [data-mode="idiomas"]');
  await p.click('[data-up-lang="en"]');
  await p.locator('.tl-no:not(.bloq)').first().click();
  await focoEm(p, /Conheça as palavras/);
  await conferir(p, 'conhecer as palavras');
  await p.evaluate(() => { const s = window.__trilha.sessao, i = s.ex.findIndex(e => e.tipo === 'escolha'); s.ex.splice(1, 0, ...s.ex.splice(i, 1)); }); // ordem sorteada: garante uma de alternativas
  await p.click('[data-tl="continuar"]');
  await focoEm(p, /Como se diz|O que significa/);
  const op = p.locator('.tl-op').first(), texto = await op.textContent();
  if (/Como se diz/.test(await foco(p))) assert.equal(await op.getAttribute('lang'), 'en');
  await op.click();
  await focoEm(p, literal(texto)); // volta para a mesma opção
  await p.click('[data-tl="verificar"]');
  await p.waitForFunction(() => /Muito bem!|Resposta certa:/.test(document.getElementById('up-voz').textContent));
  await focoEm(p, /./);
  await conferir(p, 'lição respondida');
  await p.click('[data-tl="continuar"]');
  await p.waitForFunction(() => document.activeElement.matches('.tl-enun'));
  assert.equal(await p.textContent('#up-voz'), '');
}));

test('janela de aviso: o foco entra, não escapa com Tab, Esc fecha e volta ao botão', () => com(async p => {
  p.on('filechooser', () => {}); // liga a escuta antes: o Enter é mais rápido que ela
  await p.evaluate(AXE);
  await p.evaluate(() => { document.querySelectorAll('.up-mais, .up-copia-conta').forEach(d => { d.open = true; }); });
  const abrir = p.locator('main [data-es="restaurar"]').first();
  const rotulo = (await abrir.textContent()).trim();
  await abrir.focus();
  const [fc] = await Promise.all([p.waitForEvent('filechooser'), p.keyboard.press('Enter')]);
  await fc.setFiles({ name: 'ficticio.json', mimeType: 'application/json', buffer: Buffer.from('nao e uma copia') });
  await p.waitForSelector('#up-backup [role="dialog"]');
  await conferir(p, 'janela da cópia');
  for (let i = 0; i < 6; i++) { await p.keyboard.press('Tab'); assert.ok(await p.evaluate(() => !!document.activeElement.closest('#up-backup')), 'Tab ' + i); }
  await p.keyboard.press('Escape');
  await p.waitForSelector('#up-backup', { state: 'detached' });
  await focoEm(p, literal(rotulo));
}));
