'use strict';
// Piloto v3.2 de M01.U01 (23/12/2026): palpite antes da explicação, figuras sem internet, segunda tentativa, prática que
// pode ficar pendente e argumentação com os próprios registros; o diagnóstico do módulo vem antes.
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
  await p.click('[data-es="dg-duvida"]'); await p.click('.dg-op[data-v="c"]'); // certa, com dúvida
  assert.equal(await p.getAttribute('[data-es="dg-duvida"]', 'aria-pressed'), 'false', 'a dúvida vale só para uma pergunta');
  for (let i = 0; i < 13; i++) await p.click('.dg-op[data-v="nao-sei"]');
  await p.click('[data-es="dg-concluir"]');
  const t = await p.textContent('.dg-resultado');
  assert.match(t, /Isto não é nota nem mostra domínio/); assert.match(t, /1 de 2Conferir com outro exemplo/); assert.match(t, /1 de 2 · 1 "ainda não sei" · 1 em dúvidaConferir/);
  assert.equal((t.match(/0 de 2 · 2 "ainda não sei"Começar pela introdução/g) || []).length, 6);
  const s = await estado(p), r = s.percursoPiloto['M01.U00@v3'];
  assert.equal(Object.keys(r.escolhas).length, 16); assert.equal(r.escolhas['diagnostico:q01'].primeira, 'b'); assert.equal(r.escolhas['diagnostico:q01'].inseguro, undefined); assert.equal(r.escolhas['diagnostico:q03'].inseguro, true);
  assert.deepEqual(r.aval || {}, {}); assert.equal((s.percurso || {})['M01.U01'], undefined);
  assert.equal(await p.evaluate(async () => (await window.UPBackup.analisar(JSON.stringify(await window.UPBackup.criar()))).ok), true, 'entra na cópia dos estudos');
  await p.click('[data-es="dg-seguir"]');
  assert.equal(await p.locator('.tl-caminho .tl-no[aria-disabled="true"]').count(), 6);
}));

test('Duas certas, uma marcada como dúvida: o app sugere outro exemplo, não um desafio', () => {
  const ini = JSON.parse(JSON.stringify(FICTICIOS)), em = '2000-01-02T10:00:00.000Z';
  ini.up_universidade_v1.percursoPiloto = { 'M01.U00@v3': { passos: { diagnostico: { feito: '2000-01-02' } }, respostas: {}, ajudas: [], escolhas: { 'diagnostico:q01': { primeira: 'b', em, inseguro: true }, 'diagnostico:q02': { primeira: 'a', em }, 'diagnostico:q03': { primeira: 'c', em }, 'diagnostico:q04': { primeira: 'c', em } } } };
  return comApp(ini, async p => {
    await p.click('[data-es="dg-abrir"]');
    const t = await p.textContent('.dg-resultado');
    assert.match(t, /2 de 2 · 1 em dúvidaConferir com outro exemplo/); assert.match(t, /2 de 2Tentar um desafio/);
    await p.click('[data-es="dg-seguir"]'); await p.click('.up-hero button');
    assert.match(await p.textContent('.pc-sondagem'), /Mais um exemplo antes de começar/);
  });
});

test('Revisão de 30 dias em duas telas: o resultado só aparece depois da previsão guardada', () => {
  const ini = JSON.parse(JSON.stringify(FICTICIOS)), f = { feito: '2000-01-03' };
  ini.up_universidade_v1.percursoPiloto = { 'M01.U01@v5': { passos: { 'u01-comeco': f }, respostas: {}, escolhas: {}, ajudas: [], conclusao: { data: '2000-01-01' }, passoRev: 2, proxima: '2000-02-08', revisoes: [] } };
  return comApp(ini, async p => {
    const abrir = async () => { await abrirMais(p); await p.evaluate(() => document.querySelectorAll('.pc-acomp details').forEach(d => { d.open = true; })); };
    const reg = async () => (await estado(p)).percursoPiloto['M01.U01@v5'];
    await abrir();
    assert.match(await p.textContent('.pc-rev-tarefa'), /uma torre parece inclinada/); assert.doesNotMatch(await p.textContent('.pc-acomp'), /menos inclinada/, 'o resultado ainda não aparece');
    assert.equal(await p.locator('[data-es="pc-revisao"]').count(), 0, 'não dá para marcar antes da previsão');
    await p.click('[data-es="pc-rev-prever"]'); assert.equal((await reg()).revAberta, undefined, 'sem texto não avança');
    await p.fill('#pc-rv-r', 'FICTICIO-PREVISAO'); await p.click('[data-es="pc-rev-prever"]');
    await p.reload(); await p.waitForFunction(() => window.__universidade); await abrir();
    const t = await p.textContent('.pc-rev-tarefa'); assert.match(t, /FICTICIO-PREVISAO/); assert.match(t, /menos inclinada/, 'fechou e abriu: continua na segunda tela');
    if (process.env.FOTO) await p.locator('.pc-retencao').screenshot({ path: process.env.FOTO });
    await larguraOk(p, 'revisão');
    await p.fill('#pc-rv-r', 'FICTICIO-CONCLUSAO'); await p.click('[data-es="pc-revisao"][data-v="retida"]');
    const r = await reg(); assert.deepEqual([r.revisoes[0].previsao, r.revisoes[0].resposta, r.passoRev], ['FICTICIO-PREVISAO', 'FICTICIO-CONCLUSAO', 3]);
    await abrir(); assert.match(await p.textContent('.pc-rev-tarefa'), /Planeje uma demonstração/); assert.equal(await p.locator('[data-es="pc-revisao"]').count(), 2, 'a revisão seguinte tem uma tela só');
    assert.equal(await p.evaluate(async () => (await window.UPBackup.analisar(JSON.stringify(await window.UPBackup.criar()))).ok), true, 'cópia aceita');
  });
});

test('Quem já tinha etapas feitas não fica preso no diagnóstico; os registros da v1, v2 e v3 continuam guardados', () => {
  const ini = JSON.parse(JSON.stringify(FICTICIOS));
  const v = t => ({ passos: { 'u01-diagnostico': { feito: '2000-01-02' } }, respostas: { 'u01-diagnostico:vejo': { original: { texto: t, em: '2000-01-02T10:00:00.000Z' } } }, escolhas: {}, ajudas: [] });
  ini.up_universidade_v1.percursoPiloto = { 'M01.U01@v1': v('FICTICIO-V1'), 'M01.U01@v2': v('FICTICIO-V2'), 'M01.U01@v3': v('FICTICIO-V3'), 'M01.U01@v5': { passos: { 'u01-comeco': { feito: '2000-01-03' } }, respostas: {}, escolhas: {}, ajudas: [] } };
  return comApp(ini, async p => {
    await p.click('.up-hero button');
    assert.equal(await passo(p), 'u01-aula');
    const s = (await estado(p)).percursoPiloto;
    assert.equal(s['M01.U01@v1'].respostas['u01-diagnostico:vejo'].original.texto, 'FICTICIO-V1');
    assert.equal(s['M01.U01@v2'].respostas['u01-diagnostico:vejo'].original.texto, 'FICTICIO-V2');
    assert.equal(s['M01.U01@v3'].respostas['u01-diagnostico:vejo'].original.texto, 'FICTICIO-V3');
    await p.click('[data-es="pc-voltar"]'); await abrirMais(p);
    assert.match(await p.textContent('.pc-acomp'), /Piloto v3\.2:/);
    assert.match(await p.textContent('.pc-acomp'), /Registros de piloto guardados \(3\)/);
  });
});

const esc = (p, s, i, o) => p.click(`[data-es="pc-escolher"][data-v="${s}:${i}"][data-o="${o}"]`);
const guardar = async (p, s, c, txt) => { await p.fill(`#pc-c-${s}-${c}`, txt || `FICTICIO-${s}-${c}`); await p.click(`[data-es="pc-guardar"][data-v="${s}:${c}"]`); };
const seguir = p => p.click('[data-es="pc-bloco"]');
const concluir = p => p.click('[data-es="pc-feito"]');
const larguraOk = async (p, onde) => assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'sem corte lateral: ' + onde);

test('Percurso v3.2 inteiro: palpite, segunda tentativa, figuras, escrita que cresce, prática pendente; domínio continua NA', () => comApp(FICTICIOS, async p => {
  await diagnostico(p);
  assert.match(await p.textContent('.up-hero button'), /Continuar estudo/);
  assert.equal(await p.locator('.tl-comecar').textContent(), 'Você está aqui');
  await p.click('.up-hero button');
  // 1 Observe: só toques, com o palpite antes de qualquer explicação
  assert.equal(await passo(p), 'u01-comeco');
  assert.equal(await p.locator('#main-content .pc-campo').count(), 0, 'primeira etapa sem escrita');
  assert.doesNotMatch(await p.textContent('.pc-passo + *'), /refração/i);
  assert.match(await p.textContent('.pc-sondagem'), /Um desafio antes de começar/, 'acertou as duas: recebe um desafio opcional');
  assert.equal(await p.locator('[data-es="pc-feito"], [data-es="pc-bloco"]').count(), 0, 'a parte seguinte espera a resposta');
  await esc(p, 'u01-comeco', 'i1', 'a');
  assert.match(await p.textContent('.pc-blocos'), /Ainda não é essa\. Pista: Procure a frase que não diz o que causou.*Tente mais uma vez/);
  assert.equal(await p.locator('[data-es="pc-bloco"]').count(), 0, 'espera a segunda tentativa');
  await esc(p, 'u01-comeco', 'i1', 'b');
  assert.match(await p.textContent('.pc-blocos'), /conta só o que aparece/);
  await seguir(p); await esc(p, 'u01-comeco', 'palpite', 'a');
  assert.match(await p.textContent('.pc-blocos'), /Palpite guardado/);
  await seguir(p); await esc(p, 'u01-comeco', 'i3', 'a'); await concluir(p);
  // 2 Aprenda
  assert.equal(await passo(p), 'u01-aula');
  await p.click('.pc-termo[data-v="estímulo"]');
  assert.match(await p.textContent('.pc-def'), /mudança que os sentidos podem detectar/);
  await p.click('.pc-termo[data-v="estímulo"]'); assert.equal(await p.locator('.pc-def').count(), 0);
  await esc(p, 'u01-aula', 'i1', 'c'); await seguir(p);
  await p.click('[data-fig-a="forma:luz"]'); assert.match(await p.textContent('[data-fig="forma"]'), /era um casaco/);
  await esc(p, 'u01-aula', 'i2', 'a'); await seguir(p);
  await p.click('[data-fig-a="letras:mostrar"]'); assert.match((await p.textContent('.fig-letras')).replace(/\s+/g, ' '), /A O A E U A I O A E A/);
  await p.waitForFunction(() => !/I/.test(document.querySelector('.fig-letras').textContent), null, { timeout: 9000 });
  assert.doesNotMatch(await p.textContent('.pc-blocos'), /dá prioridade a algumas/, 'a explicação espera a resposta');
  await esc(p, 'u01-aula', 'letra', 'c'); await esc(p, 'u01-aula', 'i3', 'b'); await seguir(p);
  const meio = () => p.evaluate(() => document.querySelector('[data-fig="simbolo"] path').getAttribute('d'));
  const entreLetras = await meio(); await p.click('[data-fig-a="simbolo:numeros"]'); assert.equal(await meio(), entreLetras, 'o desenho do meio é o mesmo');
  await esc(p, 'u01-aula', 'i4', 'a'); await seguir(p);
  await p.locator('[data-fig-r="luz"]').fill('0'); assert.match(await p.textContent('[data-fig="luz"]'), /passou reta/);
  assert.equal(await p.locator('#main-content .pc-campo').count(), 1, 'a primeira escrita é uma frase para completar');
  await guardar(p, 'u01-aula', 'refracao', 'FICTICIO-muda de direção'); assert.match(await p.textContent('.pc-exemplo'), /É só um jeito possível/); await seguir(p);
  await guardar(p, 'u01-aula', 'explique'); await larguraOk(p, 'aula'); await concluir(p);
  // 3 Diferencie
  assert.equal(await passo(p), 'u01-relato-causa');
  for (const g of ['g1', 'g2', 'g3', 'g4', 'g5']) await esc(p, 'u01-relato-causa', g, 'registro');
  assert.equal(await p.locator('.pc-extra').count(), 0, 'os relatos misturados vêm depois dos seis');
  await esc(p, 'u01-relato-causa', 'g6', 'registro');
  await esc(p, 'u01-relato-causa', 'm1', 'b'); await esc(p, 'u01-relato-causa', 'm2', 'c');
  await guardar(p, 'u01-relato-causa', 'justifique'); await concluir(p);
  assert.match(await p.textContent('.pc-rec'), /Reforço recomendado.*Reforço A/s);
  await p.click('.up-hero button');
  // 4 Compare: a medida só aparece quando se pede
  assert.equal(await passo(p), 'u01-fontes');
  assert.doesNotMatch(await p.textContent('[data-fig="linhas"]'), /Diferença/);
  await p.locator('[data-fig-r="linhas"]').fill('174'); await p.click('[data-fig-a="linhas:medir"]');
  assert.match(await p.textContent('[data-fig="linhas"]'), /Diferença: 5,0% do comprimento da linha, para a direita/);
  for (const c of ['ml-resultado', 'acrescentou']) await guardar(p, 'u01-fontes', c);
  assert.match(await p.textContent('.pc-opcionais summary'), /7 materiais opcionais/);
  await concluir(p);
  // 5 Investigue: sem os materiais, segue e a prática fica pendente
  assert.equal(await passo(p), 'u01-laboratorio');
  await p.click('[data-es="pc-adiar"]');
  assert.equal(await passo(p), 'u01-sintese');
  let r = (await estado(p)).percursoPiloto['M01.U01@v5'];
  assert.ok(r.passos['u01-laboratorio'].adiado && !r.passos['u01-laboratorio'].feito, 'adiar não é fazer');
  assert.match(await p.textContent('.pc-relembrar'), /A forma do lápis mudou/, 'o palpite do começo volta aqui');
  assert.match(await p.textContent('.pc-relembrar'), /Prática pendente/);
  await p.click('[data-es="pc-voltar"]');
  assert.match(await p.textContent('.tl-nos .pc-est-adiada'), /Prática pendente/);
  // D3 fica travado enquanto a prática do objetivo estiver pendente
  await abrirMais(p); await p.evaluate(() => document.querySelectorAll('.pc-acomp details').forEach(d => { d.open = true; }));
  await p.selectOption('#pc-av-n-o3', 'D3'); await p.fill('#pc-av-e-o3', 'FICTICIO'); await p.check('#pc-av-i-o3'); await p.click('[data-es="pc-avaliar"][data-v="o3"]');
  assert.match(await p.textContent('#toast-msg'), /Prática pendente/);
  // Volta e faz a experiência: cada registro abre o seguinte
  await p.click('.tl-nos [data-p="u01-laboratorio"]');
  for (const cs of [['previsao'], ['seco'], ['agua'], ['lado'], ['regua']]) { for (const c of cs) await guardar(p, 'u01-laboratorio', c); await seguir(p); }
  await esc(p, 'u01-laboratorio', 'sem-dobra', 'c'); await guardar(p, 'u01-laboratorio', 'conclusao');
  await larguraOk(p, 'laboratório'); await concluir(p);
  // 6 Defenda sua ideia, com os registros à vista
  assert.equal(await passo(p), 'u01-sintese');
  assert.match(await p.textContent('.pc-relembrar'), /FICTICIO-u01-laboratorio-agua/);
  for (const c of ['sintese', 'defesa', 'atencao-experiencia', 'duvida']) await guardar(p, 'u01-sintese', c);
  await larguraOk(p, 'síntese'); await concluir(p);
  assert.equal(await passo(p), 'u01-avaliacao');
  const resumo = await p.inputValue('.pc-resumo');
  for (const x of ['PILOTO v3.2', 'Palpite (sem certo nem errado)', 'Perguntas de toque: 1 de 2', '(acertei na segunda tentativa)', '5 de 8 certas', 'O lápis pode parecer dobrado porque a luz FICTICIO-muda de direção', 'FICTICIO-u01-sintese-atencao-experiencia', 'NA (não avaliado)']) assert.ok(resumo.includes(x), 'resumo sem: ' + x);
  r = (await estado(p)).percursoPiloto['M01.U01@v5'];
  assert.deepEqual(r.aval, {}, 'concluir etapas não dá domínio');
  assert.deepEqual([r.escolhas['u01-comeco:i1'].primeira, r.escolhas['u01-comeco:i1'].segunda], ['a', 'b'], 'a primeira escolha fica guardada');
  assert.equal(await p.evaluate(async () => (await window.UPBackup.analisar(JSON.stringify(await window.UPBackup.criar()))).ok), true, 'cópia dos estudos aceita os registros novos');
}));

test('Prática pendente continua pendente ao fechar e abrir; aparece no resumo e aceita atividade equivalente do professor', () => {
  const ini = JSON.parse(JSON.stringify(FICTICIOS)), f = { feito: '2000-01-03' };
  ini.up_universidade_v1.percursoPiloto = { 'M01.U01@v5': { passos: { 'u01-comeco': f, 'u01-aula': f, 'u01-relato-causa': f, 'u01-fontes': f, 'u01-laboratorio': { adiado: '2000-01-04' }, 'u01-sintese': f }, respostas: {}, escolhas: {}, ajudas: [] } };
  return comApp(ini, async p => {
    await p.click('.up-hero button');
    assert.equal(await passo(p), 'u01-avaliacao', 'a prática pendente não trava o estudo');
    assert.match(await p.inputValue('.pc-resumo'), /PRÁTICA PENDENTE desde 04\/01\/2000\] Investigue/);
    await p.reload(); await p.waitForFunction(() => window.__universidade); await p.click('.pc-acoes [data-es="pc-voltar"]');
    await p.click('.tl-nos [data-p="u01-laboratorio"]'); await p.click('.pc-adiada summary');
    await p.fill('#pc-alt-u01-laboratorio', 'FICTICIO-ATIVIDADE'); await p.click('[data-es="pc-alternativa"]');
    const x = (await estado(p)).percursoPiloto['M01.U01@v5'].passos['u01-laboratorio'];
    assert.ok(x.feito && x.alternativa === 'FICTICIO-ATIVIDADE' && !x.adiado);
  });
});

test('Revisar: cartão novo só até a unidade em estudo; cartão já visto e aula escolhida no filtro continuam', () => comApp(FICTICIOS, async p => {
  const r = await p.evaluate(() => { const U = window.__universidade, S = U.S; S.filtro = 'all'; S.newByDay = { date: '', n: 0 };
    const de = c => U.D.aulas.find(a => a.id === c.aulaId).unidade, cs = U.allCards(), futuro = cs.find(c => de(c) === 'M01.U03'), visto = cs.find(c => de(c) === 'M01.U02');
    S.srs[visto.id] = { ivl: 1, due: 1, reps: 1 }; U.irPara('exercicios', 'revisar');
    const n = +document.querySelector('.es-card .es-muted').textContent.match(/\d+/)[0];
    const possiveis = cs.filter(c => de(c) === 'M01.U01' && !S.srs[c.id]).length, devidos = cs.filter(c => S.srs[c.id] && S.srs[c.id].due <= Date.now()).length;
    S.filtro = futuro.aulaId; S.newByDay = { date: '', n: 0 }; U.irPara('exercicios', 'revisar');
    return { n, max: possiveis + devidos, devidos, comFiltro: +document.querySelector('.es-card .es-muted').textContent.match(/\d+/)[0] }; });
  assert.ok(r.n <= r.max && r.n >= r.devidos, JSON.stringify(r)); assert.ok(r.comFiltro > 0);
}));

test('Aula com exemplo e contraexemplo só depois da resposta; extra "A mesma pista, outra causa" do começo ao fim', () => {
  const ini = JSON.parse(JSON.stringify(FICTICIOS)), f = { feito: '2000-01-03' };
  ini.up_universidade_v1.percursoPiloto = { 'M01.U01@v5': { passos: { 'u01-comeco': f, 'u01-relato-causa': f, 'u01-fontes': f, 'u01-laboratorio': f, 'u01-sintese': f }, respostas: {}, escolhas: {}, ajudas: [] } };
  return comApp(ini, async p => {
    const responder = async (s, it) => { const v = await p.evaluate(([s, it]) => window.UPPercurso.itensDe([].concat(window.UP_PERCURSOS[0].passos, window.UP_PERCURSOS[0].aprofundamento).find(x => x.id === s)).find(x => x.id === it).certo, [s, it]);
      await p.click(`[data-es="pc-escolher"][data-v="${s}:${it}"][data-o="${v}"]`); };
    await p.evaluate(() => window.__universidade.irPara('percurso')); await p.click('.tl-nos [data-p="u01-aula"]');
    assert.equal(await p.locator('.pc-contraste').count(), 0, 'o contraexemplo não aparece antes da resposta');
    const daAula = await p.evaluate(() => window.UP_PERCURSOS[0].passos[1].blocos[0].itens.map(x => x.id));
    for (const it of daAula) await responder('u01-aula', it);
    assert.match(await p.textContent('.pc-contraste'), /Não é/); await larguraOk(p, 'contraexemplo');
    await p.evaluate(() => { const U = window.__universidade, r = U.S.percursoPiloto['M01.U01@v5']; r.passos['u01-aula'] = { feito: '2000-01-03' }; U.irPara('percurso'); });
    if (await p.locator('.pc-passo').count()) await p.click('[data-es="pc-voltar"]');
    await p.evaluate(() => document.querySelectorAll('.tl-caminho details').forEach(d => { d.open = true; }));
    await p.click('.pc-ap [data-p="u01-ap-causas"]');
    assert.equal(await passo(p), 'u01-ap-causas');
    for (const bloco of [['i1', 'i2'], ['i3', 'i4'], ['i5']]) { for (const it of bloco) await responder('u01-ap-causas', it); await larguraOk(p, 'extra'); await p.click('[data-es="pc-bloco"]'); }
    await guardar(p, 'u01-ap-causas', 'duas-causas'); await p.click('[data-es="pc-feito"]');
    const r = (await estado(p)).percursoPiloto['M01.U01@v5'];
    assert.ok(r.passos['u01-ap-causas'].feito); assert.deepEqual(r.aval, {}, 'o extra não dá domínio');
  });
});
