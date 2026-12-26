// P11: fila celular → PC com KV simulado. Nenhuma rede, nenhuma chave real.
import test from 'node:test';
import assert from 'node:assert/strict';
import { atender, impressaoDaChave, textoAssinado, _zerarContagens, FILA, COFRE } from '../worker.js';

const ORIGEM = 'https://flaaugustosilva-cell.github.io';
const b64url = b => Buffer.from(b).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
async function aparelho() {
  const par = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign', 'verify']);
  const publica = new Uint8Array(await crypto.subtle.exportKey('raw', par.publicKey));
  return { par, publica, impressao: await impressaoDaChave(publica) };
}
const CEL = await aparelho(), PC = await aparelho(), ESTRANHO = await aparelho();
const sha = async t => Buffer.from(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t))).toString('hex');
async function pedir(ap, metodo, corpo, env, agora = Date.now()) {
  const segundos = Math.floor(agora / 1000), nonce = b64url(crypto.getRandomValues(new Uint8Array(16)));
  const bruto = corpo === undefined ? '' : JSON.stringify(corpo);
  const sig = new Uint8Array(await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, ap.par.privateKey,
    new TextEncoder().encode(textoAssinado(metodo, '/v1/fila', String(segundos), await sha(bruto), nonce))));
  const headers = { origin: ORIGEM, 'content-type': 'application/json', authorization: `QP2 ${b64url(ap.publica)}.${segundos}.${nonce}.${b64url(sig)}` };
  const r = await atender(new Request('https://ponte.exemplo.invalid/v1/fila', { method: metodo, headers, body: metodo === 'POST' ? bruto : undefined }), env, { agora });
  return { status: r.status, corpo: await r.json() };
}
function kv() { const m = new Map(), prazos = new Map(); return { m, prazos, get: async k => m.get(k) ?? null, put: async (k, v, o) => { m.set(k, v); prazos.set(k, o && o.expirationTtl); } }; }
const env = () => ({ PONTE_LIGADA: 'sim', ORIGENS: ORIGEM, TOKENS_SHA256: `${CEL.impressao},${PC.impressao}`, LIMITE_POR_MINUTO: '100', COFRE: kv() });
const bloco = n => ({ f: COFRE.formato, iv: b64url(new Uint8Array(12).fill(n)), c: b64url(new TextEncoder().encode('CIFRADO-' + n)), z: 0 });

test('celular pede, PC lê e apaga; a cópia central não é tocada', async () => {
  _zerarContagens(); const e = env();
  const p = await pedir(CEL, 'POST', { acao: 'pedir', dados: bloco(1) }, e);
  assert.equal(p.status, 200); assert.match(p.corpo.id, /^[0-9a-f]{16}$/);
  const l = await pedir(PC, 'GET', undefined, e);
  assert.equal(l.corpo.fila.length, 1); assert.deepEqual(l.corpo.fila[0].dados, bloco(1));
  const a = await pedir(PC, 'POST', { acao: 'apagar', ids: [p.corpo.id] }, e);
  assert.equal(a.corpo.apagados, 1);
  assert.equal((await pedir(PC, 'GET', undefined, e)).corpo.fila.length, 0);
  assert.equal(e.COFRE.m.has(COFRE.chave), false);
});

test('expira em 24 h, teto de 20 e de tamanho, formato e aparelho estranho recusados', async () => {
  _zerarContagens(); const e = env(); const t0 = Date.now() - FILA.validadeMs - 5000;
  await pedir(CEL, 'POST', { acao: 'pedir', dados: bloco(1) }, e, t0);
  assert.equal((await pedir(PC, "GET", undefined, e)).corpo.fila.length, 0);
  for (let i = 0; i < FILA.max; i++) assert.equal((await pedir(CEL, 'POST', { acao: 'pedir', dados: bloco(2) }, e)).status, 200);
  assert.equal((await pedir(CEL, 'POST', { acao: 'pedir', dados: bloco(3) }, e)).corpo.erro, 'fila_cheia');
  const grande = { ...bloco(4), c: 'A'.repeat(FILA.maxC + 1) };
  assert.equal((await pedir(CEL, 'POST', { acao: 'pedir', dados: grande }, e)).status, 400);
  assert.equal((await pedir(CEL, 'POST', { acao: 'pedir', dados: { f: 'x' } }, e)).status, 400);
  assert.equal((await pedir(CEL, 'POST', { acao: 'executar' }, e)).status, 400);
  assert.equal((await pedir(ESTRANHO, 'GET', undefined, e)).status, 401);
});

test('a fila some sozinha: o prazo do KV acompanha o pedido mais novo e nunca passa de 24 h', async () => {
  _zerarContagens(); const e = env(), t0 = Date.now(), dia = 24 * 3600;
  const pedido = n => ({ acao: 'pedir', dados: { f: 'qc/1', iv: b64url(new Uint8Array(12).fill(n)), c: b64url(new TextEncoder().encode('CIFRADO-' + n)), z: 1 } });
  const id1 = (await pedir(CEL, 'POST', pedido(1), e, t0)).corpo.id;
  assert.equal(e.COFRE.prazos.get(FILA.chave), dia);
  const id2 = (await pedir(CEL, 'POST', pedido(2), e, t0 + 3600e3)).corpo.id;
  assert.equal(e.COFRE.prazos.get(FILA.chave), dia);
  await pedir(PC, 'POST', { acao: 'apagar', ids: [id2] }, e, t0 + 7200e3);
  assert.equal(e.COFRE.prazos.get(FILA.chave), dia - 7200, 'sobrou o primeiro, que vence antes');
  await pedir(PC, 'POST', { acao: 'apagar', ids: [id1] }, e, t0 + 7300e3);
  assert.equal(e.COFRE.prazos.get(FILA.chave), 60);
});

test('falha ou estrago ao ler a fila não é "fila vazia": nada é gravado por cima', async () => {
  _zerarContagens(); const e = env(), ler = e.COFRE.get;
  for (const i of [1, 2]) await pedir(CEL, 'POST', { acao: 'pedir', dados: bloco(i) }, e);
  const guardada = e.COFRE.m.get(FILA.chave);
  e.COFRE.get = async () => { throw new Error('KV fora'); };
  for (const c of [{ acao: 'pedir', dados: bloco(3) }, { acao: 'apagar', ids: ['x'] }]) {
    const r = await pedir(CEL, 'POST', c, e);
    assert.equal(r.status, 503); assert.equal(r.corpo.erro, 'fila_indisponivel');
  }
  assert.equal((await pedir(PC, 'GET', undefined, e)).status, 503);
  e.COFRE.get = ler;
  assert.equal(e.COFRE.m.get(FILA.chave), guardada);
  assert.equal((await pedir(PC, 'GET', undefined, e)).corpo.fila.length, 2);
  for (const ruim of ['[{"id":', '{}']) { e.COFRE.m.set(FILA.chave, ruim); assert.equal((await pedir(CEL, 'POST', { acao: 'pedir', dados: bloco(3) }, e)).status, 503); }
});
