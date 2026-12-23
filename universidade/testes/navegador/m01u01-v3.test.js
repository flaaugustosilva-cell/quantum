'use strict';
// Piloto v3 de M01.U01 (22/12/2026): linguagem simples, do toque à escrita, com o diagnóstico do módulo inteiro antes.
// Só dados fictícios, sem rede externa.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { servidor, abrirMais, FICTICIOS, MARCAS } = require('./apoio');

async function comApp(dados, corpo) {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const p = await nav.newPage({ viewport: { width: 390, height: 844 } });
    const erros = [], externos = []; p.setDefaultTimeout(7000);
    p.on('pageerror', e => erros.push(e.message));
    p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) erros.push(m.text()); });
    await p.route('**/*', r => r.request().url().startsWith(srv.url) ? r.continue() : (externos.push(r.request().url()), r.abort()));
    await p.addInitScript(ini => {
      if (sessionStorage.getItem('iniciado')) return;
      sessionStorage.setItem('iniciado', '1');
      for (const [k, v] of Object.entries(ini)) localStorage.setItem(k, JSON.stringify(v));
    }, dados);
    await p.goto(srv.url + '#estudar');
    await p.waitForFunction(() => window.__universidade);
    await corpo(p);
    for (const [k, f] of Object.entries(MARCAS)) assert.ok(f(await p.evaluate(x => JSON.parse(localStorage.getItem(x)), k)), 'registro preservado: ' + k);
    assert.deepEqual(erros, []); assert.deepEqual(externos, []);
  } finally { await nav?.close(); await srv.fechar(); }
}
const estado = p => p.evaluate(() => JSON.parse(localStorage.getItem('up_universidade_v1')));
const passo = p => p.getAttribute('.pc-passo', 'data-passo');
const certas = p => p.evaluate(() => window.UP_DIAGNOSTICOS[0].perguntas.map(q => q.certo));
async function diagnostico(p) {
  await p.click('.up-hero button');
  for (const c of await certas(p)) await p.click(`[data-es="dg-escolher"][data-v="${c}"]`);
  await p.click('[data-es="dg-concluir"]'); await p.click('[data-es="dg-seguir"]');
}

test('Diagnóstico do módulo: vem antes da etapa 1, volta, retoma, mostra o ponto de partida e não dá nota nem domínio', () => comApp(FICTICIOS, async p => {
  assert.match(await p.textContent('.up-hero'), /Comece pelo diagnóstico do módulo/);
  assert.equal(await p.locator('.tl-caminho .tl-no[aria-disabled="true"]').count(), 7, 'as etapas esperam o diagnóstico');
  await p.click('[data-es="pc-abrir"][data-p="u01-comeco"]', { force: true });
  assert.equal(await p.locator('.pc-passo').count(), 0);
  assert.match(await p.textContent('#toast-msg'), /Conclua antes: Diagnóstico do módulo/);
  await p.click('.up-hero button');
  assert.equal(await p.locator('.dg-op').count(), 4, 'três alternativas e "Ainda não sei"');
  assert.equal(await p.locator('#main-content textarea').count(), 0, 'nada para escrever');
  await p.click('[data-v="a"].dg-op'); await p.click('.dg-op[data-v="c"]');
  assert.match(await p.textContent('.dg-card'), /Pergunta 3 de 16/);
  assert.doesNotMatch(await p.textContent('.dg-card'), /Certo|acertou/, 'sem retorno durante o diagnóstico');
  // Voltar e trocar a primeira
  await p.click('[data-es="dg-anterior"]'); await p.click('[data-es="dg-anterior"]');
  assert.equal(await p.getAttribute('.dg-op[data-v="a"]', 'aria-pressed'), 'true');
  await p.click('.dg-op[data-v="b"]');
  // Fechar e abrir: continua na primeira sem resposta
  await p.reload(); await p.waitForFunction(() => window.__universidade);
  assert.match(await p.textContent('.dg-no'), /2 de 16 respondidas/);
  await p.click('.up-hero button');
  assert.match(await p.textContent('.dg-card'), /Pergunta 3 de 16/);
  for (let i = 0; i < 14; i++) await p.click('.dg-op[data-v="nao-sei"]');
  await p.click('[data-es="dg-concluir"]');
  const t = await p.textContent('.dg-resultado');
  assert.match(t, /Isto não é nota/); assert.match(t, /2 de 2Já conhece a base/); assert.equal((t.match(/0 de 2Começar do zero/g) || []).length, 7);
  const s = await estado(p), r = s.percursoPiloto['M01.U00@v1'];
  assert.equal(Object.keys(r.escolhas).length, 16); assert.equal(r.escolhas['diagnostico:q01'].primeira, 'b');
  assert.deepEqual(r.aval || {}, {}); assert.equal((s.percurso || {})['M01.U01'], undefined);
  assert.equal(await p.evaluate(async () => (await window.UPBackup.analisar(JSON.stringify(await window.UPBackup.criar()))).ok), true, 'entra na cópia dos estudos');
  await p.click('[data-es="dg-seguir"]');
  assert.equal(await p.locator('.tl-caminho .tl-no[aria-disabled="true"]').count(), 6);
}));

test('Quem já tinha etapas feitas não fica preso no diagnóstico; os registros da v1 e da v2 continuam guardados', () => {
  const ini = JSON.parse(JSON.stringify(FICTICIOS));
  const v = t => ({ passos: { 'u01-diagnostico': { feito: '2000-01-02' } }, respostas: { 'u01-diagnostico:vejo': { original: { texto: t, em: '2000-01-02T10:00:00.000Z' } } }, escolhas: {}, ajudas: [] });
  ini.up_universidade_v1.percursoPiloto = { 'M01.U01@v1': v('FICTICIO-V1'), 'M01.U01@v2': v('FICTICIO-V2'), 'M01.U01@v3': { passos: { 'u01-comeco': { feito: '2000-01-03' } }, respostas: {}, escolhas: {}, ajudas: [] } };
  return comApp(ini, async p => {
    await p.click('.up-hero button');
    assert.equal(await passo(p), 'u01-aula');
    const s = (await estado(p)).percursoPiloto;
    assert.equal(s['M01.U01@v1'].respostas['u01-diagnostico:vejo'].original.texto, 'FICTICIO-V1');
    assert.equal(s['M01.U01@v2'].respostas['u01-diagnostico:vejo'].original.texto, 'FICTICIO-V2');
    await p.click('[data-es="pc-voltar"]'); await abrirMais(p);
    assert.match(await p.textContent('.pc-acomp'), /Registros de piloto guardados \(2\)/);
  });
});

test('Percurso v3 inteiro: toque primeiro, escrita depois; cada parte abre a seguinte; erro leva ao reforço; domínio continua NA', () => comApp(FICTICIOS, async p => {
  await diagnostico(p);
  await p.click('.up-hero button');
  assert.equal(await passo(p), 'u01-comeco');
  assert.equal(await p.locator('#main-content .pc-campo').count(), 0, 'primeira etapa sem escrita');
  assert.equal(await p.locator('[data-es="pc-feito"]').count(), 0, 'só dá para concluir na última parte');
  assert.equal(await p.locator('[data-es="pc-bloco"]').count(), 0, 'a parte seguinte espera a resposta');
  const esc = (s, i, o) => p.click(`[data-es="pc-escolher"][data-v="${s}:${i}"][data-o="${o}"]`);
  await esc('u01-comeco', 'i1', 'b');
  assert.match(await p.textContent('.pc-toque'), /Não foi dessa vez\..*conta só o que apareceu/);
  await p.click('[data-es="pc-bloco"]'); await esc('u01-comeco', 'i2', 'b');
  await p.click('[data-es="pc-feito"]');
  assert.equal(await passo(p), 'u01-aula');
  for (const [i, o] of [['i1', 'c'], ['i2', 'b'], ['i3', 'a'], ['i4', 'c']]) {
    assert.equal(await p.locator('#main-content .pc-campo').count(), 0, 'as quatro primeiras partes são só de toque');
    assert.equal(await p.locator('.pc-consulta summary').count(), 1, 'só as palavras da unidade; "Mais a fundo" vem no fim');
    await esc('u01-aula', i, o); await p.click('[data-es="pc-bloco"]');
  }
  const guardar = async (s, c) => { await p.fill(`#pc-c-${s}-${c}`, `FICTICIO-${s}-${c}`); await p.click(`[data-es="pc-guardar"][data-v="${s}:${c}"]`); };
  await guardar('u01-aula', 'refracao'); await p.click('[data-es="pc-bloco"]');
  await guardar('u01-aula', 'teste'); await guardar('u01-aula', 'explique');
  assert.ok(await p.locator('.pc-consulta summary').count() > 1);
  await p.click('[data-es="pc-feito"]');
  assert.equal(await passo(p), 'u01-relato-causa');
  for (const g of ['g1', 'g2', 'g3', 'g4', 'g5', 'g6']) await esc('u01-relato-causa', g, 'registro');
  await p.click('[data-es="pc-feito"]');
  assert.match(await p.textContent('.pc-rec'), /Reforço recomendado.*Reforço A/s);
  await p.click('.up-hero button');
  for (const [s, cs] of [['u01-fontes', ['previsao', 'ml-resultado', 'acrescentou']], ['u01-laboratorio', ['previsao', 'seco', 'agua', 'lado', 'regua', 'conclusao']], ['u01-sintese', ['sintese', 'atencao-experiencia', 'defesa', 'duvida']]]) {
    assert.equal(await passo(p), s);
    for (const c of cs) await guardar(s, c);
    assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'sem corte lateral: ' + s);
    await p.click('[data-es="pc-feito"]');
  }
  assert.equal(await passo(p), 'u01-avaliacao');
  const resumo = await p.inputValue('.pc-resumo');
  for (const x of ['PILOTO v3', 'Perguntas de toque: 1 de 2', 'Perguntas de toque: 4 de 4', '3 de 6 certas', 'FICTICIO-u01-sintese-defesa', 'NA (não avaliado)']) assert.ok(resumo.includes(x), 'resumo sem: ' + x);
  assert.deepEqual((await estado(p)).percursoPiloto['M01.U01@v3'].aval, {}, 'concluir etapas não dá domínio');
}));
