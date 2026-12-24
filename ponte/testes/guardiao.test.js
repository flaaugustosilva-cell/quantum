// 22i: guardião ↔ celular, com um D1 simulado sobre SQLite em memória. Nenhuma rede, nenhuma chave real.
import test from 'node:test';
import assert from 'node:assert/strict';
import { DatabaseSync } from 'node:sqlite';
import { atender, impressaoDaChave, textoAssinado, _zerarContagens, GUARDIAO } from '../worker.js';

const ORIGEM = 'https://flaaugustosilva-cell.github.io';
const b64url = b => Buffer.from(b).toString('base64url');
async function aparelho() {
  const par = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign', 'verify']);
  const publica = new Uint8Array(await crypto.subtle.exportKey('raw', par.publicKey));
  return { par, publica, impressao: await impressaoDaChave(publica) };
}
const CEL = await aparelho(), PC = await aparelho(), ESTRANHO = await aparelho();
const sha = async t => Buffer.from(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t))).toString('hex');
async function pedir(ap, corpo, env, opcoes = {}, metodo = 'POST') {
  const agora = opcoes.agora || Date.now();
  const segundos = Math.floor(agora / 1000), nonce = b64url(crypto.getRandomValues(new Uint8Array(16)));
  const bruto = metodo === 'POST' ? JSON.stringify(corpo) : '';
  const sig = new Uint8Array(await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, ap.par.privateKey,
    new TextEncoder().encode(textoAssinado(metodo, '/v1/guardiao', String(segundos), await sha(bruto), nonce))));
  const headers = { origin: ORIGEM, 'content-type': 'application/json', authorization: `QP2 ${b64url(ap.publica)}.${segundos}.${nonce}.${b64url(sig)}` };
  const r = await atender(new Request('https://ponte.exemplo.invalid/v1/guardiao', { method: metodo, headers, body: metodo === 'POST' ? bruto : undefined }), env, { agora, ...opcoes });
  return { status: r.status, corpo: await r.json() };
}
function d1() {
  const db = new DatabaseSync(':memory:');
  return { db, prepare(sql) {
    const comando = v => ({ bind: (...x) => comando(x), first: async () => db.prepare(sql).get(...v) ?? null,
      run: async () => ({ meta: { changes: Number(db.prepare(sql).run(...v).changes) } }) });
    return comando([]);
  } };
}
const env = () => ({ PONTE_LIGADA: 'sim', ORIGENS: ORIGEM, TOKENS_SHA256: `${CEL.impressao},${PC.impressao}`, LIMITE_POR_MINUTO: '1', AVISOS: d1() });
const ID = 'a'.repeat(32), ID2 = 'b'.repeat(32), ASS = 'A'.repeat(86);
const dados = n => ({ f: 'qe/1', k: 'K'.repeat(342), iv: 'I'.repeat(16), c: 'C'.repeat(30) + n });

test('pedido vai, assinatura volta, uma resposta só, e some quando o PC retira', async () => {
  _zerarContagens(); const e = env();
  assert.equal((await pedir(CEL, { acao: 'ver' }, e)).corpo.pedido, null);           // antes de a tabela existir
  assert.equal((await pedir(PC, { acao: 'pedir', id: ID, dados: dados(1) }, e)).status, 200);
  assert.deepEqual((await pedir(CEL, { acao: 'ver' }, e)).corpo.pedido, { id: ID, dados: dados(1) });
  assert.equal((await pedir(PC, { acao: 'buscar', id: ID }, e)).corpo.resposta, null);
  assert.equal((await pedir(CEL, { acao: 'responder', id: ID, decisao: 'autorizado', assinatura: ASS }, e)).status, 200);
  assert.equal((await pedir(CEL, { acao: 'responder', id: ID, decisao: 'recusado' }, e)).status, 409);
  assert.equal((await pedir(CEL, { acao: 'ver' }, e)).corpo.pedido, null);
  assert.deepEqual((await pedir(PC, { acao: 'buscar', id: ID }, e)).corpo.resposta, { decisao: 'autorizado', assinatura: ASS });
  await pedir(PC, { acao: 'retirar', id: ID }, e);
  assert.equal((await pedir(PC, { acao: 'buscar', id: ID }, e)).corpo.resposta, null);
});

test('número novo toma o lugar; resposta ao velho, vencida ou de aparelho estranho não entra', async () => {
  _zerarContagens(); const e = env(), t = Date.now();
  await pedir(PC, { acao: 'pedir', id: ID, dados: dados(1) }, e);
  await pedir(PC, { acao: 'pedir', id: ID2, dados: dados(2) }, e);
  assert.equal((await pedir(CEL, { acao: 'responder', id: ID, decisao: 'recusado' }, e)).status, 409);
  await pedir(PC, { acao: 'retirar', id: ID }, e);                                    // retirar o velho não apaga o novo
  assert.equal((await pedir(CEL, { acao: 'ver' }, e)).corpo.pedido.id, ID2);
  assert.equal((await pedir(ESTRANHO, { acao: 'ver' }, e)).status, 401);
  const depois = { agora: t + GUARDIAO.validadeMs + 5000 };
  assert.equal((await pedir(CEL, { acao: 'ver' }, e, depois)).corpo.pedido, null);
  assert.equal((await pedir(CEL, { acao: 'responder', id: ID2, decisao: 'recusado' }, e, depois)).status, 409);
});

test('a espera acorda com pedido novo, ignora o já visto e tem fim', async () => {
  _zerarContagens(); const e = env(); let voltas = 0;
  const r = await pedir(CEL, { acao: 'ver', esperar: true }, e, { dormir: async () => { if (++voltas === 3) await pedir(PC, { acao: 'pedir', id: ID, dados: dados(1) }, e); } });
  assert.equal(r.corpo.pedido.id, ID); assert.equal(voltas, 3);
  voltas = 0;
  const s = await pedir(CEL, { acao: 'ver', esperar: true, visto: ID }, e, { dormir: async () => { voltas++; } });
  assert.equal(s.corpo.pedido, null); assert.equal(voltas, GUARDIAO.esperaMs / GUARDIAO.passoMs);
});

test('vencido sai da tabela, e responder antes de haver tabela não finge que entregou', async () => {
  _zerarContagens(); const e = env(), quantos = async () => (await e.AVISOS.prepare('SELECT COUNT(*) AS n FROM avisos').bind().first()).n;
  assert.equal((await pedir(CEL, { acao: 'responder', id: ID, decisao: 'recusado' }, e)).status, 409);
  await pedir(PC, { acao: 'pedir', id: ID, dados: dados(1) }, e);
  await pedir(CEL, { acao: 'cadastrar', chaves: { assina: 'B'.repeat(87), cifra: 'M'.repeat(392) } }, e);
  assert.equal(await quantos(), 2);
  await pedir(CEL, { acao: 'ver', esperar: true }, e, { agora: Date.now() + GUARDIAO.cadastroMs + 1000, dormir: async () => {} });
  assert.equal(await quantos(), 0);
});

test('cadastro guarda só chaves públicas, por 10 minutos', async () => {
  _zerarContagens(); const e = env(), chaves = { assina: 'B'.repeat(87), cifra: 'M'.repeat(392) };
  assert.equal((await pedir(CEL, { acao: 'cadastrar', chaves: { ...chaves, extra: 'x' } }, e)).status, 200);
  assert.deepEqual((await pedir(PC, { acao: 'cadastro' }, e)).corpo.chaves, chaves);
  assert.equal((await pedir(PC, { acao: 'cadastro' }, e, { agora: Date.now() + GUARDIAO.cadastroMs + 1000 })).corpo.chaves, null);
});

test('formato, tamanho, limite próprio e falta da ligação', async () => {
  _zerarContagens(); const e = env();
  for (const c of [null, [], { acao: 'x' }, { acao: 'pedir', id: 'A', dados: dados(1) }, { acao: 'pedir', id: ID, dados: { f: 'qc/1' } },
    { acao: 'responder', id: ID, decisao: 'autorizado' }, { acao: 'responder', id: ID, decisao: 'sim', assinatura: ASS },
    { acao: 'cadastrar', chaves: {} }]) assert.equal((await pedir(PC, c, e)).status, 400);
  assert.equal((await pedir(PC, { acao: 'pedir', id: ID, dados: { ...dados(1), c: 'C'.repeat(GUARDIAO.maxBytes) } }, e)).status, 413);
  assert.equal((await pedir(PC, undefined, e, {}, 'GET')).status, 405);
  assert.equal((await pedir(PC, { acao: 'ver' }, { ...e, AVISOS: undefined })).corpo.erro, 'avisos_sem_configuracao');
  _zerarContagens();
  for (let i = 0; i < GUARDIAO.porMinuto; i++) assert.equal((await pedir(CEL, { acao: 'ver' }, e)).status, 200);
  assert.equal((await pedir(CEL, { acao: 'ver' }, e)).status, 429);
  assert.equal((await pedir(PC, { acao: 'ver' }, e)).status, 200);
});
