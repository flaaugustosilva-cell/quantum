// Juntar dois aparelhos (celular e PC) sem duplicar atividade nem perder resposta (app/backup.js, "mesclar").
// Cada caso faz a troca nos dois sentidos, como a Conta QUANTUM faz. Só dados fictícios.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const RAIZ = path.join(__dirname, '..', '..');
const g = { crypto: globalThis.crypto, TextEncoder, Uint8Array, Date, JSON };
g.window = g; vm.createContext(g);
for (const a of ['app/nucleo.js', 'app/migracoes.js', 'conteudo/ids-legado.js', 'app/backup.js']) vm.runInContext(fs.readFileSync(path.join(RAIZ, a), 'utf8'), g);
const B = g.UPBackup;
const U = 'up_universidade_v1', DIA = 864e5;
const clone = v => JSON.parse(JSON.stringify(v));

function aparelho(uni) {
  const m = new Map([[U, JSON.stringify(Object.assign({ esquema: 2, srs: {} }, uni))]]);
  return { get length() { return m.size; }, key: i => [...m.keys()][i] ?? null, getItem: k => (m.has(k) ? m.get(k) : null), setItem: (k, v) => { m.set(k, String(v)); }, removeItem: k => { m.delete(k); } };
}
const uni = st => JSON.parse(st.getItem(U));
const conflitos = st => (JSON.parse(st.getItem(B.CHAVE_CONFLITOS)) || { itens: [] }).itens;
async function receber(destino, origem) {
  // Como em app/conta.js: só os registros principais viajam (as cópias de segurança ficam em cada aparelho).
  const so = { length: B.PRINCIPAIS.length, key: i => B.PRINCIPAIS[i], getItem: k => origem.getItem(k) };
  const a = await B.analisar(JSON.stringify(await B.criar(so)));
  assert.equal(a.ok, true, a.erros.join('; '));
  const p = B.planejar(a, 'mesclar', destino), r = B.aplicar(p, destino);
  assert.equal(r.ok, true);
  return p;
}
// Troca completa e repetida: depois da primeira volta, repetir não pode mudar mais nada.
async function trocar(cel, pc) {
  await receber(pc, cel); await receber(cel, pc); await receber(pc, cel);
  const antes = [cel, pc].map(uni);
  assert.equal((await receber(cel, pc)).mudancas, 0, 'repetir no celular não muda nada');
  assert.equal((await receber(pc, cel)).mudancas, 0, 'repetir no PC não muda nada');
  assert.deepEqual([cel, pc].map(uni), antes);
}

const contrib = (extra = {}) => Object.assign({ data: '2000-01-01', agente: 'Estudante', contribuicao: 'FICTICIO-C1', fonte: '', estado: 'Pendente', destino: 'Caderno' }, extra);
const HIST = [{ data: '2000-01-02', de: 'Pendente' }];
const nomes = st => uni(st).contrib['M01.U01'].map(c => c.contribuicao + ':' + c.estado);

test('contribuição com estado atualizado num aparelho não vira duas', async () => {
  for (const inverter of [false, true]) {
    const velho = aparelho({ contrib: { 'M01.U01': [contrib()] } });
    const novo = aparelho({ contrib: { 'M01.U01': [contrib({ estado: 'Auditado', historico: HIST })] } });
    await trocar(...(inverter ? [novo, velho] : [velho, novo]));
    for (const st of [velho, novo]) { assert.deepEqual(nomes(st), ['FICTICIO-C1:Auditado']); assert.deepEqual(uni(st).contrib['M01.U01'][0].historico, HIST); }
  }
});

test('contribuição mudada nos dois aparelhos: fica uma, e a outra versão fica guardada', async () => {
  const cel = aparelho({ contrib: { 'M01.U01': [contrib({ estado: 'Auditado', historico: HIST })] } });
  const pc = aparelho({ contrib: { 'M01.U01': [contrib({ estado: 'Corrigido', historico: HIST })] } });
  await trocar(cel, pc);
  assert.deepEqual(nomes(cel), ['FICTICIO-C1:Auditado']); assert.deepEqual(nomes(pc), ['FICTICIO-C1:Corrigido']);
  assert.ok(conflitos(cel).some(c => c.backup.estado === 'Corrigido'));
});

test('contribuições realmente diferentes continuam todas', async () => {
  const cel = aparelho({ contrib: { 'M01.U01': [contrib()] } });
  const pc = aparelho({ contrib: { 'M01.U01': [contrib({ contribuicao: 'FICTICIO-C2' }), contrib({ fonte: 'FICTICIO-FONTE' })] } });
  await trocar(cel, pc);
  for (const st of [cel, pc]) assert.equal(uni(st).contrib['M01.U01'].length, 3);
});

const ciclo = (rev, passo, proxima, extra = {}) => Object.assign({ aval: {}, conclusao: { data: '2000-01-01' }, revisoes: rev, proxima }, extra);
const rv = (dia, etapa, nota = '') => ({ data: '2000-01-' + dia, resultado: 'retida', nota, etapa });
const CASOS = [['un', 'M01.U01', 'passo'], ['percurso', 'M01.U01', 'passoRev'], ['percursoPiloto', 'M01.U01@v2', 'passoRev']];

test('unidade concluída num aparelho não é pedida de novo no outro', async () => {
  for (const [grupo, cod, passo] of CASOS) {
    const cel = aparelho({ [grupo]: { [cod]: { aval: {}, conclusao: null, revisoes: [], [passo]: 0, proxima: '' } } }); // unidade só aberta
    const pc = aparelho({ [grupo]: { [cod]: ciclo([], 0, '2000-01-02', { [passo]: 0 }) } });
    await trocar(cel, pc);
    for (const st of [cel, pc]) { const r = uni(st)[grupo][cod]; assert.deepEqual(r.conclusao, { data: '2000-01-01' }, grupo); assert.equal(r.proxima, '2000-01-02', grupo); }
    assert.equal(conflitos(cel).length, 0);
  }
});

test('revisão feita num aparelho não é pedida de novo no outro', async () => {
  for (const [grupo, cod, passo] of CASOS) {
    const cel = aparelho({ [grupo]: { [cod]: ciclo([], 0, '2000-01-02', { [passo]: 0 }) } });
    const pc = aparelho({ [grupo]: { [cod]: ciclo([rv('02', 0)], 1, '2000-01-09', { [passo]: 1 }) } });
    await trocar(cel, pc);
    for (const st of [cel, pc]) { const r = uni(st)[grupo][cod]; assert.equal(r.revisoes.length, 1); assert.equal(r[passo], 1, grupo); assert.equal(r.proxima, '2000-01-09', grupo); }
  }
});

test('revisões diferentes sem rede nos dois: as duas ficam e vale a agenda da mais recente', async () => {
  const cel = aparelho({ un: { 'M01.U01': ciclo([rv('02', 0, 'FICTICIO-CEL')], 1, '2000-01-09', { passo: 1 }) } });
  const pc = aparelho({ un: { 'M01.U01': ciclo([rv('03', 0, 'FICTICIO-PC'), rv('10', 1)], 2, '2000-02-09', { passo: 2 }) } });
  await trocar(cel, pc);
  for (const st of [cel, pc]) {
    const r = uni(st).un['M01.U01'];
    assert.deepEqual(r.revisoes.map(x => x.data), ['2000-01-02', '2000-01-03', '2000-01-10']);
    assert.equal(r.passo, 2); assert.equal(r.proxima, '2000-02-09');
  }
});

test('ciclo de revisões cumprido (sem próxima data) não reabre', async () => {
  const quatro = [rv('02', 0), rv('09', 1), rv('20', 2), rv('28', 3)];
  const cel = aparelho({ un: { 'M01.U01': ciclo(quatro.slice(0, 3), 3, '2000-01-28', { passo: 3 }) } });
  const pc = aparelho({ un: { 'M01.U01': ciclo(quatro, 4, '', { passo: 4 }) } });
  await trocar(cel, pc);
  for (const st of [cel, pc]) { assert.equal(uni(st).un['M01.U01'].proxima, ''); assert.equal(uni(st).un['M01.U01'].revisoes.length, 4); }
});

test('cartão: vale a revisão mais recente, nos dois sentidos, e a outra fica guardada', async () => {
  const t = Date.UTC(2000, 0, 10);
  const velho = { ivl: 1, due: t, reps: 1 }, novo = { ivl: 3, due: t + 4 * DIA, reps: 2 }; // revisto em 9 e em 11
  const cel = aparelho({ srs: { 'q:M01.U01:b1:p01': velho } }), pc = aparelho({ srs: { 'q:M01.U01:b1:p01': novo } });
  await trocar(cel, pc);
  for (const st of [cel, pc]) { assert.deepEqual(uni(st).srs['q:M01.U01:b1:p01'], novo); assert.ok(conflitos(st).length); }
  // "Errei" por último: volta a vencer, mesmo com data de volta menor.
  const errou = { ivl: 0, due: t + 5 * DIA, reps: 3 }, longe = { ivl: 30, due: t + 31 * DIA, reps: 2 };
  assert.deepEqual(clone(B.mesclar({ srs: { x: longe } }, { srs: { x: errou } }, [], [], [])).srs.x, errou);
  // Idiomas guarda a data da última revisão em "last".
  const i1 = { ef: 2.5, int: 6, reps: 2, due: t + 6 * DIA, last: t }, i2 = { ef: 2.3, int: 0, reps: 0, due: t + DIA, last: t + DIA };
  assert.deepEqual(clone(B.mesclar({ srs: { x: i1 } }, { srs: { x: i2 } }, [], [], [])).srs.x, i2);
});

test('avaliações e correções ficam em ordem de data: a última é mesmo a mais recente, sem perder nenhuma', async () => {
  const av = (d, n) => ({ data: '2000-01-' + d, nivel: n, evidencia: 'FICTICIO', registradoEm: `2000-01-${d}T10:00:00.000Z` });
  const cor = (d, t) => ({ texto: t, em: `2000-01-${d}T10:00:00.000Z` });
  const reg = (avs, cs) => ({ percurso: { 'M01.U01': { passos: {}, respostas: { 'e1:c1': { original: cor('01', 'ORIGINAL'), correcoes: cs } }, escolhas: {}, aval: { o1: avs }, conclusao: null, revisoes: [], passoRev: 0, proxima: '' } } });
  const cel = aparelho(reg([av('05', 'D3')], [cor('05', 'NOVA')])), pc = aparelho(reg([av('02', 'D1')], [cor('02', 'ANTIGA')]));
  await trocar(cel, pc);
  for (const st of [cel, pc]) {
    const r = uni(st).percurso['M01.U01'];
    assert.deepEqual(r.aval.o1.map(x => x.nivel), ['D1', 'D3']);
    assert.deepEqual(r.respostas['e1:c1'].correcoes.map(x => x.texto), ['ANTIGA', 'NOVA']);
    assert.equal(r.respostas['e1:c1'].original.texto, 'ORIGINAL');
  }
});

test('plano do dia: marcas de ontem não aparecem feitas hoje; no mesmo dia, somam', async () => {
  const ontem = { data: '2000-01-01', modo: '3h', feitos: [0, 1, 2] }, hoje = { data: '2000-01-02', modo: '3h', feitos: [0] };
  const cel = aparelho({ hoje: ontem }), pc = aparelho({ hoje });
  await trocar(cel, pc);
  for (const st of [cel, pc]) assert.deepEqual(uni(st).hoje, hoje);
  const a = aparelho({ hoje: { data: '2000-01-02', modo: '3h', feitos: [2] } }), b = aparelho({ hoje });
  await trocar(a, b);
  for (const st of [a, b]) assert.deepEqual([...uni(st).hoje.feitos].sort(), [0, 2]);
  // Planos diferentes no mesmo dia: os números das marcas não significam a mesma atividade, então não se somam.
  const c = aparelho({ hoje: { data: '2000-01-02', modo: '1h', feitos: [1] } });
  await receber(c, b);
  assert.deepEqual(uni(c).hoje, { data: '2000-01-02', modo: '1h', feitos: [1] });
});

test('intervalos próprios de revisão não viram uma lista misturada', async () => {
  const cel = aparelho({ percurso: { 'M01.U01': { intervalos: [1, 7, 30, 90] } } }), pc = aparelho({ percurso: { 'M01.U01': { intervalos: [2, 7, 30, 90] } } });
  await trocar(cel, pc);
  assert.deepEqual(uni(cel).percurso['M01.U01'].intervalos, [1, 7, 30, 90]);
  assert.deepEqual(uni(pc).percurso['M01.U01'].intervalos, [2, 7, 30, 90]);
});

test('agenda deixada para trás pela regra antiga: a revisão feita não volta a ser pedida', async () => {
  const y = rv('02', 0, 'FICTICIO-Y'), x0 = rv('03', 0), x1 = rv('10', 1);
  // O celular já tinha juntado com o app antigo: tem todas as revisões, mas a agenda velha.
  for (const pcRev of [[x0, x1], [y, x0, x1]]) {
    const cel = aparelho({ un: { 'M01.U01': ciclo([y, x0, x1], 1, '2000-01-09', { passo: 1 }) } });
    const pc = aparelho({ un: { 'M01.U01': ciclo(pcRev, 2, '2000-02-09', { passo: 2 }) } });
    await trocar(cel, pc);
    for (const st of [cel, pc]) { const r = uni(st).un['M01.U01']; assert.equal(r.passo, 2); assert.equal(r.proxima, '2000-02-09'); assert.equal(r.revisoes.length, 3); }
  }
});

test('três aparelhos: cada versão descartada de um cartão fica guardada', async () => {
  const t = Date.UTC(2000, 0, 10), id = 'q:M01.U01:b1:p01', c = (d, reps) => ({ srs: { [id]: { ivl: 1, due: t + d * DIA, reps } } });
  const a = aparelho(c(1, 11)), b = aparelho(c(5, 15)), d = aparelho(c(0, 10));
  await receber(d, b); await receber(a, d);
  assert.equal(uni(a).srs[id].reps, 15);
  const guardadas = conflitos(a).map(x => x.atual.reps);
  assert.ok(guardadas.includes(10) && guardadas.includes(11), JSON.stringify(guardadas));
});

test('contribuição já duplicada pela regra antiga volta a ser uma, no estado mais novo', async () => {
  const p = contrib(), ac = contrib({ estado: 'Auditado', historico: HIST }), inc = contrib({ estado: 'Incorporado', historico: HIST.concat({ data: '2000-01-03', de: 'Auditado' }) });
  const cel = aparelho({ contrib: { 'M01.U01': [p, inc] } }), pc = aparelho({ contrib: { 'M01.U01': [p, ac] } });
  await trocar(cel, pc);
  for (const st of [cel, pc]) assert.deepEqual(nomes(st), ['FICTICIO-C1:Incorporado']);
});

test('app fechado no meio da junção: ao reabrir e juntar de novo, uma conclusão só e nada perdido', async () => {
  for (let corte = 1; corte <= 4; corte++) {
    const cel = aparelho({ un: { 'M01.U01': ciclo([], 0, '2000-01-02', { passo: 0 }) }, contrib: { 'M01.U01': [contrib()] } });
    const pc = aparelho({ un: { 'M01.U01': ciclo([rv('02', 0)], 1, '2000-01-09', { passo: 1 }) }, contrib: { 'M01.U01': [contrib({ estado: 'Auditado', historico: HIST }), contrib({ contribuicao: 'FICTICIO-C2' })] } });
    const a = await B.analisar(JSON.stringify(await B.criar(pc)));
    let n = 0; const cai = f => (...x) => { if (++n > corte) throw new Error('app fechado'); return f(...x); };
    const instavel = { get length() { return cel.length; }, key: cel.key, getItem: cel.getItem, setItem: cai(cel.setItem), removeItem: cai(cel.removeItem) };
    B.aplicar(B.planejar(a, 'mesclar', instavel), instavel);
    B.recuperar(cel);
    assert.equal(cel.getItem(B.CHAVE_DIARIO), null, 'corte ' + corte);
    await trocar(cel, pc);
    for (const st of [cel, pc]) {
      assert.deepEqual(uni(st).un['M01.U01'].revisoes.length, 1, 'corte ' + corte); assert.equal(uni(st).un['M01.U01'].proxima, '2000-01-09');
      assert.deepEqual(nomes(st).sort(), ['FICTICIO-C1:Auditado', 'FICTICIO-C2:Pendente'], 'corte ' + corte);
    }
  }
});
