'use strict';
// 22/12/2026 (pedido do Flavio): na Universidade e nos Idiomas, a etapa seguinte só abre quando a atual é concluída.
// Só a tela muda: nada do que já estava registrado some. Dados fictícios.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { servidor, abrirMais, liberarAte, ehPercurso, servirV2, comDiag, FICTICIOS, MARCAS } = require('./apoio');

async function comApp(dados, corpo) {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const p = await nav.newPage({ viewport: { width: 390, height: 844 } });
    const erros = []; p.on('pageerror', e => erros.push(e.message)); p.setDefaultTimeout(7000);
    await p.route('**/*', r => !r.request().url().startsWith(srv.url) ? r.abort() : ehPercurso(r.request().url()) ? servirV2(r) : r.continue());
    await p.addInitScript(ini => {
      if (sessionStorage.getItem('iniciado')) return;
      sessionStorage.setItem('iniciado', '1');
      for (const [k, v] of Object.entries(ini)) localStorage.setItem(k, JSON.stringify(v));
    }, comDiag(dados));
    await p.goto(srv.url + '#estudar');
    await p.waitForFunction(() => window.__universidade && window.__trilha && window.__libras);
    await corpo(p);
    assert.deepEqual(erros, []);
  } finally { await nav?.close(); await srv.fechar(); }
}
const copia = x => JSON.parse(JSON.stringify(x));
const no = id => `.tl-nos [data-es="pc-abrir"][data-p="${id}"]`;
const aviso = p => p.locator('#toast-msg').textContent();
const ler = (p, k) => p.evaluate(x => JSON.parse(localStorage.getItem(x)), k);

test('Universidade: etapa bloqueada não abre com o toque e diz o que falta; abre quando a anterior é concluída', () => comApp(FICTICIOS, async p => {
  assert.equal(await p.locator('.tl-nos .tl-no[aria-disabled="true"]').count(), 6);
  await p.click(no('u01-aula'), { force: true }); // o Playwright não toca sozinho em aria-disabled; a pessoa toca
  assert.equal(await p.locator('.pc-passo').count(), 0);
  assert.match(await aviso(p), /Bloqueada\. Conclua antes: .*Diagnóstico/i);
  await p.click(no('u01-diagnostico'));
  for (const c of ['vejo', 'explicacao', 'teste', 'nao-sei']) { await p.fill(`#pc-c-u01-diagnostico-${c}`, 'FICTICIO'); await p.click(`[data-es="pc-guardar"][data-v="u01-diagnostico:${c}"]`); }
  await p.click('[data-es="pc-feito"]');
  assert.match(await p.getAttribute('.pc-passo', 'data-passo'), /u01-aula/, 'concluir abre a seguinte');
  await p.click('[data-es="pc-voltar"]');
  assert.equal(await p.locator('.tl-nos .tl-no[aria-disabled="true"]').count(), 5);
  await p.click(no('u01-diagnostico'));
  assert.match(await p.getAttribute('.pc-passo', 'data-passo'), /u01-diagnostico/, 'etapa concluída continua aberta');
}));

test('Universidade: laboratório e aprofundamento também respeitam a ordem; recuperação fica sempre aberta', () => comApp(FICTICIOS, async p => {
  await abrirMais(p);
  await p.click('.pc-lab [data-es="pc-abrir"][data-p="u01-laboratorio"]', { force: true });
  assert.equal(await p.locator('.pc-passo').count(), 0);
  await p.evaluate(() => document.querySelectorAll('.tl-caminho details').forEach(d => { d.open = true; }));
  const extras = p.locator('.tl-caminho details [data-es="pc-abrir"]');
  assert.equal(await extras.and(p.locator('[aria-disabled="true"]')).count(), 5, 'os cinco aprofundamentos');
  await p.click('[data-es="pc-abrir"][data-p="u01-rec-relato"]');
  assert.match(await p.getAttribute('.pc-passo', 'data-passo'), /u01-rec-relato/);
  await liberarAte(p, 'u01-avaliacao');
  await p.click('[data-es="pc-voltar"]');
  assert.equal(await p.locator('#main-content [data-es="pc-abrir"][aria-disabled="true"]').count(), 0, 'com seis etapas feitas, tudo abre');
}));

test('Universidade: quem estava numa etapa agora bloqueada volta à trilha, e o que escreveu continua guardado', () => {
  const ini = copia(FICTICIOS), piloto = { 'M01.U01@v2': { passos: {}, respostas: { 'u01-sintese:sintese': { original: { texto: 'FICTICIO-ADIANTADO', em: '2000-01-02T10:00:00.000Z' } } }, escolhas: {}, ajudas: [] } };
  Object.assign(ini.up_universidade_v1, { tab: 'percurso', pcUn: 'M01.U01', pcPasso: 'u01-sintese', percursoPiloto: piloto });
  return comApp(ini, async p => {
    assert.equal(await p.locator('.pc-passo').count(), 0);
    assert.ok(await p.locator('.tl-caminho').isVisible());
    assert.equal((await ler(p, 'up_universidade_v1')).percursoPiloto['M01.U01@v2'].respostas['u01-sintese:sintese'].original.texto, 'FICTICIO-ADIANTADO');
    await liberarAte(p, 'u01-sintese');
    await p.evaluate(() => { window.__universidade.S.pcPasso = ''; window.__universidade.irPara('percurso'); });
    await p.click(no('u01-sintese'));
    assert.match(await p.textContent('#main-content'), /FICTICIO-ADIANTADO/);
    for (const [k, f] of Object.entries(MARCAS)) assert.ok(f(await ler(p, k)), k);
  });
});

test('Idiomas: lição bloqueada mostra o cadeado e não abre; em Libras a unidade seguinte abre depois da anterior', () => comApp(FICTICIOS, async p => {
  await p.click('#mode-switch [data-mode="idiomas"]');
  for (const l of ['en', 'zh']) {
    await p.click(`[data-up-lang="${l}"]`);
    const bl = p.locator('.tl-no.bloq');
    assert.ok(await bl.count() > 0);
    assert.equal((await bl.first().textContent()).trim(), '🔒');
    await bl.first().click({ force: true });
    assert.equal(await p.locator('.tl-enun').count(), 0, 'a lição não começa');
    assert.match(await aviso(p), /Bloqueada\. Conclua antes:/);
  }
  await p.click('[data-up-lang="libras"]');
  const total = await p.locator('.lb-unid').count();
  assert.equal(await p.locator('.lb-bloq').count(), total - 1);
  // Unidade 1 toda certa: abre só a segunda.
  await p.evaluate(() => { const T = window.__trilingua, l = JSON.parse(localStorage.getItem('up_libras_v1'));
    T.lessonById(T.LESSONS[0].id).vocab.forEach(id => { l.sinais[id] = { visto: true, acertos: 1 }; }); l.ativo = true; localStorage.setItem('up_libras_v1', JSON.stringify(l)); });
  await p.reload();
  await p.waitForSelector('.lb-unid');
  assert.equal(await p.locator('.lb-bloq').count(), total - 2);
}));
