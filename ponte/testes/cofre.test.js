// P5: cofre da conta (cópia central cifrada) com KV simulado. Nenhuma rede, nenhuma chave real.
import test from 'node:test';
import assert from 'node:assert/strict';
import { DatabaseSync } from 'node:sqlite';
import { atender, impressaoDaChave, textoAssinado, _zerarContagens, COFRE } from '../worker.js';

const ORIGEM = 'https://flaaugustosilva-cell.github.io';
const b64url = b => Buffer.from(b).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
async function aparelho() {
  const par = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign', 'verify']);
  const publica = new Uint8Array(await crypto.subtle.exportKey('raw', par.publicKey));
  return { par, publica, impressao: await impressaoDaChave(publica) };
}
const CEL = await aparelho(), PC = await aparelho(), ESTRANHO = await aparelho();
const sha = async t => Buffer.from(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t))).toString('hex');
async function pedir(ap, metodo, corpo, env, { origem = ORIGEM, agora = Date.now(), ...opcoes } = {}) {
  const segundos = Math.floor(agora / 1000), nonce = b64url(crypto.getRandomValues(new Uint8Array(16)));
  const bruto = corpo === undefined ? '' : JSON.stringify(corpo);
  const sig = new Uint8Array(await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, ap.par.privateKey,
    new TextEncoder().encode(textoAssinado(metodo, '/v1/cofre', String(segundos), await sha(bruto), nonce))));
  const headers = { origin: origem, 'content-type': 'application/json', authorization: `QP2 ${b64url(ap.publica)}.${segundos}.${nonce}.${b64url(sig)}` };
  const r = await atender(new Request('https://ponte.exemplo.invalid/v1/cofre', { method: metodo, headers, body: metodo === 'POST' ? bruto : undefined }), env, { agora, ...opcoes });
  return { status: r.status, corpo: await r.json() };
}
function kv() { const m = new Map(), prazos = new Map(); return { m, prazos, get: async k => m.get(k) ?? null, put: async (k, v, o) => { m.set(k, v); prazos.set(k, o && o.expirationTtl); } }; }
const env = (extra = {}) => ({ PONTE_LIGADA: 'sim', ORIGENS: ORIGEM, TOKENS_SHA256: `${CEL.impressao},${PC.impressao}`, LIMITE_POR_MINUTO: '50', COFRE: kv(), ...extra });
const bloco = n => ({ f: COFRE.formato, iv: b64url(new Uint8Array(12).fill(n)), c: b64url(new TextEncoder().encode('CIFRADO-' + n)), z: 1 });

test('cofre vazio, primeira cópia, leitura pelo outro aparelho e reenvio idempotente', async () => {
  _zerarContagens(); const e = env();
  assert.deepEqual((await pedir(CEL, 'GET', undefined, e)).corpo.cofre, null);
  const g = await pedir(CEL, 'POST', { base: null, dados: bloco(1) }, e);
  assert.equal(g.status, 200); assert.equal(g.corpo.gravado, true);
  const v1 = g.corpo.cofre_versao; assert.match(v1, /^[0-9a-f]{16}$/);
  const l = await pedir(PC, 'GET', undefined, e);
  assert.equal(l.corpo.cofre.versao, v1); assert.deepEqual(l.corpo.cofre.dados, bloco(1));
  const de_novo = await pedir(CEL, 'POST', { base: null, dados: bloco(1) }, e);
  assert.equal(de_novo.status, 200); assert.equal(de_novo.corpo.gravado, false);
});

test('gravação condicional: base antiga é recusada (409) e nada é sobrescrito', async () => {
  _zerarContagens(); const e = env();
  const v1 = (await pedir(CEL, 'POST', { base: null, dados: bloco(1) }, e)).corpo.cofre_versao;
  const v2 = (await pedir(PC, 'POST', { base: v1, dados: bloco(2) }, e)).corpo.cofre_versao;
  const c = await pedir(CEL, 'POST', { base: v1, dados: bloco(3) }, e);
  assert.equal(c.status, 409); assert.equal(c.corpo.cofre_versao, v2);
  assert.equal(JSON.parse(e.COFRE.m.get(COFRE.chave)).versao, v2);
});

test('aparelho fora da lista, origem errada, ponte desligada e sem KV: recusados sem tocar no cofre', async () => {
  _zerarContagens(); const e = env();
  assert.equal((await pedir(ESTRANHO, 'POST', { base: null, dados: bloco(1) }, e)).status, 401);
  assert.equal((await pedir(CEL, 'GET', undefined, e, { origem: 'https://mal.exemplo' })).status, 403);
  assert.equal((await pedir(CEL, 'GET', undefined, env({ PONTE_LIGADA: 'nao' }))).status, 503);
  const semKv = await pedir(CEL, 'GET', undefined, env({ COFRE: undefined }));
  assert.equal(semKv.status, 503); assert.equal(semKv.corpo.erro, 'cofre_sem_configuracao');
  assert.equal(e.COFRE.m.size, 0);
});

test('só aceita bloco cifrado no formato qc/1; texto em claro e base ausente são recusados', async () => {
  _zerarContagens(); const e = env();
  for (const dados of [{ f: 'up-backup/1', iv: 'x', c: 'y' }, { f: COFRE.formato, iv: 'curto', c: 'abc' }, { registros: { up_universidade_v1: {} } }]) {
    assert.equal((await pedir(CEL, 'POST', { base: null, dados }, e)).status, 400);
  }
  assert.equal((await pedir(CEL, 'POST', { dados: bloco(1) }, e)).status, 400);
  assert.equal(e.COFRE.m.size, 0);
});

test('limite por minuto separado do botão Q', async () => {
  _zerarContagens(); const e = env({ LIMITE_POR_MINUTO: '2' });
  assert.equal((await pedir(CEL, 'GET', undefined, e)).status, 200);
  assert.equal((await pedir(CEL, 'GET', undefined, e)).status, 200);
  assert.equal((await pedir(CEL, 'GET', undefined, e)).status, 429);
});

test('troca de cópia guarda a anterior do dia por 30 dias; a segunda troca do dia não a apaga', async () => {
  _zerarContagens(); const e = env(), dia = `${COFRE.chave}/dia/${new Date().toISOString().slice(0, 10)}`;
  const v1 = (await pedir(CEL, 'POST', { base: null, dados: bloco(1) }, e)).corpo.cofre_versao;
  assert.deepEqual([...e.COFRE.m.keys()], [COFRE.chave], 'a primeira cópia não tem anterior');
  const v2 = (await pedir(CEL, 'POST', { base: v1, dados: bloco(2) }, e)).corpo.cofre_versao;
  await pedir(CEL, 'POST', { base: v2, dados: bloco(3) }, e);
  const copias = [...e.COFRE.m.keys()].filter(k => k.startsWith(dia + '/'));
  assert.deepEqual(copias, [`${dia}/${v1}`]);
  assert.deepEqual(JSON.parse(e.COFRE.m.get(copias[0])).dados, bloco(1));
  assert.equal(e.COFRE.prazos.get(copias[0]), 30 * 86400);
  assert.equal(e.COFRE.prazos.get(COFRE.chave), undefined, 'a cópia central não vence');
});

test('aparelho só de leitura lê o cofre, mas não troca a cópia', async () => {
  _zerarContagens(); const e = env({ SO_LEITURA_SHA256: PC.impressao.toUpperCase() });
  const v1 = (await pedir(CEL, 'POST', { base: null, dados: bloco(1) }, e)).corpo.cofre_versao;
  const g = await pedir(PC, 'POST', { base: v1, dados: bloco(2) }, e);
  assert.equal(g.status, 403); assert.equal(g.corpo.erro, 'so_leitura');
  assert.equal((await pedir(PC, 'GET', undefined, e)).corpo.cofre.versao, v1);
});

test('se a leitura ou a cópia do dia falhar, a cópia central não é trocada', async () => {
  _zerarContagens(); const e = env();
  const v1 = (await pedir(CEL, 'POST', { base: null, dados: bloco(1) }, e)).corpo.cofre_versao;
  const { get, put } = e.COFRE;
  e.COFRE.get = async () => { throw new Error('fora do ar'); };
  assert.equal((await pedir(CEL, 'POST', { base: null, dados: bloco(2) }, e)).status, 503);
  e.COFRE.get = get;
  e.COFRE.put = async (k, v, o) => { if (k.includes('/dia/')) throw new Error('cheio'); return put(k, v, o); };
  await pedir(CEL, 'POST', { base: v1, dados: bloco(2) }, e).catch(() => {});
  assert.equal(JSON.parse(e.COFRE.m.get(COFRE.chave)).versao, v1);
});

// ---- 26/12/2026: dois aparelhos ao mesmo tempo, com a vez guardada num D1 simulado (SQLite em memória)
function d1() {
  const db = new DatabaseSync(':memory:');
  return { db, prepare(sql) {
    const comando = v => ({ bind: (...x) => comando(x), first: async () => db.prepare(sql).get(...v) ?? null,
      run: async () => ({ meta: { changes: Number(db.prepare(sql).run(...v).changes) } }) });
    return comando([]);
  } };
}
const pausa = () => new Promise(r => setImmediate(r));
// KV que demora um pouco: sem a vez, as duas leituras terminam antes da primeira gravação.
function kvLento() { const k = kv(), { get, put } = k; k.get = async c => { await pausa(); await pausa(); return get(c); }; k.put = async (...a) => { await pausa(); await pausa(); return put(...a); }; return k; }

test('dois envios juntos: um grava, o outro recebe conflito; nenhum "gravado" falso', async () => {
  for (let i = 0; i < 5; i++) {
    _zerarContagens(); const e = env({ AVISOS: d1(), COFRE: kvLento() }), rapido = { dormir: () => new Promise(r => setTimeout(r, 10)) };   // espera de verdade: com zero, a vez acabava antes de o outro gravar (503)
    const v1 = (await pedir(CEL, 'POST', { base: null, dados: bloco(1) }, e, rapido)).corpo.cofre_versao;
    const r = await Promise.all([pedir(CEL, 'POST', { base: v1, dados: bloco(2) }, e, rapido), pedir(PC, 'POST', { base: v1, dados: bloco(3) }, e, rapido)]);
    const ok = r.filter(x => x.status === 200), nao = r.filter(x => x.status !== 200);
    assert.equal(ok.length, 1); assert.equal(nao[0].status, 409);
    assert.equal(JSON.parse(e.COFRE.m.get(COFRE.chave)).versao, ok[0].corpo.cofre_versao);
    // Depois de juntar, o segundo grava em cima da versão certa.
    assert.equal((await pedir(PC, 'POST', { base: ok[0].corpo.cofre_versao, dados: bloco(4) }, e, rapido)).status, 200);
  }
});

test('leitura atrasada do KV é recusada; passado o prazo, vale o que está no KV (cópia restaurada à mão)', async () => {
  _zerarContagens(); const e = env({ AVISOS: d1() }), t = Date.now();
  const v1 = (await pedir(CEL, 'POST', { base: null, dados: bloco(1) }, e, { agora: t })).corpo.cofre_versao;
  const antiga = e.COFRE.m.get(COFRE.chave);
  assert.equal((await pedir(CEL, 'POST', { base: v1, dados: bloco(2) }, e, { agora: t + 1000 })).status, 200);
  e.COFRE.m.set(COFRE.chave, antiga);
  const r = await pedir(PC, 'POST', { base: v1, dados: bloco(3) }, e, { agora: t + 20000 });
  assert.equal(r.status, 503); assert.equal(r.corpo.erro, 'cofre_indisponivel');
  assert.equal(e.COFRE.m.get(COFRE.chave), antiga);
  assert.equal((await pedir(PC, 'POST', { base: v1, dados: bloco(3) }, e, { agora: t + 130000 })).status, 200);
});

test('envio lento: a vez e a hora da troca contam do momento em que ela acontece', async () => {
  _zerarContagens(); const e = env({ AVISOS: d1() }), t = Date.now();
  const v1 = (await pedir(CEL, 'POST', { base: null, dados: bloco(1) }, e, { agora: t, relogio: () => t + 90000 })).corpo.cofre_versao;
  const l = e.AVISOS.db.prepare('SELECT versao, em FROM cofre_vez').get();
  assert.equal(l.versao, v1); assert.equal(l.em, t + 90000);
  // A vez venceu no meio (o relógio pulou 31 s depois de pegá-la): não grava.
  const antes = e.COFRE.m.get(COFRE.chave); let n = 0;
  const r = await pedir(PC, 'POST', { base: v1, dados: bloco(2) }, e, { agora: t + 91000, relogio: () => t + 91000 + 31000 * n++ });
  assert.equal(r.status, 503); assert.equal(e.COFRE.m.get(COFRE.chave), antes);
});

test('vez abandonada vence sozinha; D1 com defeito não deixa gravar; só a versão fica no D1', async () => {
  _zerarContagens(); const e = env({ AVISOS: d1() }), t = Date.now();
  await pedir(CEL, 'POST', { base: null, dados: bloco(1) }, e, { agora: t });
  const v1 = JSON.parse(e.COFRE.m.get(COFRE.chave)).versao;
  e.AVISOS.db.prepare('UPDATE cofre_vez SET dono = ?, ate = ?').run('caiu', t + 30000);
  assert.equal((await pedir(CEL, 'POST', { base: v1, dados: bloco(2) }, e, { agora: t, dormir: pausa })).status, 503);
  assert.equal((await pedir(CEL, 'GET', undefined, e, { agora: t })).status, 200);
  assert.equal((await pedir(CEL, 'POST', { base: v1, dados: bloco(2) }, e, { agora: t + 31000, dormir: pausa })).status, 200);
  assert.doesNotMatch(JSON.stringify(e.AVISOS.db.prepare('SELECT * FROM cofre_vez').all()), new RegExp(bloco(2).c));
  const antes = e.COFRE.m.get(COFRE.chave);
  e.AVISOS = { prepare() { throw new Error('D1 fora'); } };
  assert.equal((await pedir(CEL, 'POST', { base: JSON.parse(antes).versao, dados: bloco(5) }, e)).status, 503);
  assert.equal(e.COFRE.m.get(COFRE.chave), antes);
});
