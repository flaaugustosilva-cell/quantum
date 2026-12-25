'use strict';
// Resumo do dia (22/12/2026): o cartão "Hoje" já abre com o que revisar e o que estudar, a partir dos registros que
// existem, sem gravar nada. Relógio fixo (terça, 15/03/2050) e dados fictícios.
const test = require('node:test');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { servidor, abrirMais, comDiag, FICTICIOS } = require('./apoio');

const AGORA = new Date(2050, 2, 15, 9, 0, 0);
const copia = o => JSON.parse(JSON.stringify(o));
const un = proxima => ({ aval: {}, conclusao: { data: '2050-01-01' }, revisoes: [], passo: 0, proxima });

async function comApp(ini, f) {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const p = await nav.newPage({ viewport: { width: 390, height: 800 } });
    const erros = [], externos = [];
    p.on('pageerror', e => erros.push(String(e)));
    await p.clock.install({ time: AGORA });
    await p.addInitScript(d => {
      if (sessionStorage.getItem('iniciado')) return;
      sessionStorage.setItem('iniciado', '1');
      for (const [k, v] of Object.entries(d)) localStorage.setItem(k, JSON.stringify(v));
    }, comDiag(ini));
    await p.route('**/*', r => r.request().url().startsWith(srv.url) ? r.continue() : (externos.push(r.request().url()), r.abort()));
    await p.goto(srv.url + '#estudar'); await abrirMais(p);
    await p.locator('.up-hoje').waitFor();
    await f(p);
    assert.deepEqual(erros, []); assert.deepEqual(externos, []);
  } finally { await nav?.close(); await srv.fechar(); }
}
const estado = p => p.evaluate(() => JSON.parse(localStorage.getItem('up_universidade_v1')));
const voltar = async p => { await p.click('[data-es-tab="trilha"]'); await p.locator('.up-hoje').waitFor(); };

test('Resumo do dia: revisões em ordem de atraso, no máximo 3, cartões, idiomas e próxima etapa; só leitura', async () => {
  const ini = copia(FICTICIOS), u = ini.up_universidade_v1;
  u.un = { 'M01.U01': un('2050-03-15'), 'M01.U02': un('2050-03-10'), 'M01.U03': un('2050-03-01'), 'M01.U04': un('2050-02-01'), 'M01.U05': un('2050-03-16') };
  u.srs = { 'q:M01.U01:b1:p01': { ivl: 3, due: 1, reps: 2 }, 'q:NAO-EXISTE:b1:p01': { ivl: 3, due: 1, reps: 2 } };
  await comApp(ini, async p => {
    const cartao = p.locator('.up-hoje');
    assert.match(await cartao.innerText(), /Terça, 15\/03/);
    assert.deepEqual(await cartao.locator('.up-res-rev b').allInnerTexts(), ['Revisar M01.U04', 'Revisar M01.U03', 'Revisar M01.U02']);
    assert.match(await cartao.innerText(), /prevista para 01\/02\/2050/);
    assert.match(await cartao.innerText(), /E mais 1 revisão\./);
    assert.equal(await cartao.locator('.up-res-cartoes b').innerText(), '1 cartão para lembrar', 'cartão sem conteúdo não conta');
    assert.equal(await cartao.locator('.up-res-idioma').count(), 0, 'idioma só aparece quando há o que revisar');
    assert.match(await cartao.locator('.up-res-estudar').innerText(), /Estudar M01\.U01[\s\S]*Próxima etapa: .+ · \d+ min/);
    const s = await estado(p);
    assert.deepEqual(s.un, u.un); assert.deepEqual(s.srs, u.srs);
    assert.equal(s.hoje.data, '', 'o resumo não escolhe plano sozinho');

    await cartao.locator('.up-res-rev button').first().click();
    assert.equal((await estado(p)).unAberta, 'M01.U04');
    await voltar(p);
    await p.locator('.up-res-estudar button').click();
    assert.equal((await estado(p)).tab, 'percurso');
    await voltar(p);
    // Um filtro antigo não pode esconder os cartões que o resumo contou.
    await p.evaluate(() => { window.__universidade.S.filtro = 'termos'; });
    await p.locator('.up-res-cartoes button').click();
    assert.match(await p.locator('.es-stats').innerText(), /1\s*Para hoje/i);
    await voltar(p);
    await p.locator('.up-hoje').getByRole('button', { name: '1 hora', exact: true }).click();
    assert.match(await p.locator('.up-hoje').innerText(), /4 revisões de unidade devidas\./);
  });
});

test('Resumo do dia: nada vencido mostra a próxima revisão; na virada do dia o resumo se refaz', async () => {
  const ini = copia(FICTICIOS);
  ini.up_universidade_v1.un = { 'M01.U02': un('2050-03-16'), 'M01.U03': un('2050-04-01') };
  await comApp(ini, async p => {
    assert.match(await p.locator('.up-hoje').innerText(), /Nada para revisar hoje\. Próxima revisão: M01\.U02, em 16\/03\/2050\./);
    assert.equal(await p.locator('.up-res-estudar').count(), 1);
    await p.clock.setFixedTime(new Date(2050, 2, 16, 8, 0, 0));
    await p.evaluate(() => document.dispatchEvent(new Event('visibilitychange')));
    assert.match(await p.locator('.up-hoje').innerText(), /Quarta, 16\/03[\s\S]*Revisar M01\.U02[\s\S]*marcada para hoje/);
  });
});

test('Resumo do dia: palavras vencidas abrem a revisão do idioma certo, mesmo com Libras ligado', async () => {
  const ini = copia(FICTICIOS);
  ini.up_universidade_v1.un = {};
  ini.up_libras_v1.ativo = true;
  await comApp(ini, async p => {
    // Vence uma palavra real de mandarim (o id vem do próprio vocabulário do app).
    await p.evaluate(() => { const T = window.__trilingua, id = T.lessonById(T.LESSONS[0].id).vocab.find(i => T.VOCAB[i].zh);
      T.state.srs[id + ':zh'] = { ef: 2.5, int: 1, reps: 1, lapses: 0, due: 1, last: 1 }; T.saveState(); });
    await p.reload(); await abrirMais(p); await p.locator('.up-hoje').waitFor();
    assert.deepEqual(await p.locator('.up-res-idioma b').allInnerTexts(), ['Mandarim: 1 cartão']);
    // O exercício (som, fala ou escrita) é sorteado, e o de som não cita o idioma: fixa o sorteio.
    await p.evaluate(() => { Math.random = () => 0.5; });
    await p.locator('.up-res-idioma button').click();
    const T = await p.evaluate(() => { const s = window.__trilingua.state; return [s.targetLang, s.activeTab, s.activeLessonId, window.__libras.ativo()]; });
    assert.deepEqual(T, ['zh', 'vocab', 'all', false]);
    assert.match(await p.locator('#main-content').innerText(), /mandarim/i);
    assert.equal(await p.evaluate(() => window.__trilingua.isDue(Object.keys(window.__trilingua.state.srs)[0].split(':')[0], 'zh')), true, 'abrir não muda a agenda');
    assert.equal(await p.locator('#lang-row [data-up-lang="zh"]').getAttribute('aria-pressed'), 'true');
  });
});

test('Resumo do dia: revisão vencida do piloto aparece marcada, abre o acompanhamento e fica fora da conta oficial', async () => {
  const ini = copia(FICTICIOS), u = ini.up_universidade_v1;
  u.un = {};
  u.percursoPiloto = { 'M01.U01@v5': { passos: {}, respostas: {}, escolhas: {}, ajudas: [], ...un('2050-03-15') } };
  await comApp(ini, async p => {
    assert.match(await p.locator('.up-res-piloto').innerText(), /Revisar M01\.U01 · piloto[\s\S]*não conta no registro oficial/);
    assert.equal(await p.locator('.up-res-rev').count(), 0);
    await p.locator('.up-res-piloto button').click();
    assert.match(await p.locator('.pc-rev-tarefa').innerText(), /Tarefa desta revisão/);
    await voltar(p);
    await p.locator('.up-hoje').getByRole('button', { name: '1 hora', exact: true }).click();
    assert.doesNotMatch(await p.locator('.up-hoje').innerText(), /revis(ão|ões) de unidade devida/);
  });
  u.percursoPiloto['M01.U01@v5'].proxima = '2050-03-16';
  await comApp(ini, async p => assert.equal(await p.locator('.up-res-piloto').count(), 0, 'só avisa no dia'));
});
