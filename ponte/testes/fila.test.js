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
function kv() { const m = new Map(); return { m, get: async k => m.get(k) ?? null, put: async (k, v) => { m.set(k, v); } }; }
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
