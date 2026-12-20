// P6 (20/12/2026): a assinatura feita pelo PC (ferramentas/conta_pc.py, Python) é aceita pela ponte.
// Vetor fixo gerado pelo conta_pc.assinar com chave de teste (escalar 123456789) e hora fixa.
import test from 'node:test';
import assert from 'node:assert/strict';
import { atender, _zerarContagens, ORIGEM_PADRAO } from '../worker.js';

const CABECALHO = 'QP2 BPtQOI8pSY0Kk60l7Ew0A3udPMPMpHh-tv7aviswA-rIn3dlyp1iiOb_c09c0I86WSHPVLIbs5i1CsDSV3-gdHI.1766224800.Ff9isV7B3vuoEdxf1u5dKw._ngvzdPcaUiBL8sRG0El7vxb0JNwaXafRX8wGvBMBIwAUWRm1BQJ507vTsAiS36Vgk5UrQskEAnocH6mVN3kvA';
const IMPRESSAO = 'd21afa185099533b4a52b370d6ba80c7821102fb10084926ffb936ce28742086';

test('GET /v1/cofre assinado pelo Python é aceito e devolve o bloco', async () => {
  _zerarContagens();
  const guardado = { versao: 'v1', em: '2026-12-20T10:00:00.000Z', dados: { f: 'qc/1', iv: 'BwcHBwcHBwcHBwcH', c: 'abc', z: 1 } };
  const env = { PONTE_LIGADA: 'sim', TOKENS_SHA256: IMPRESSAO, COFRE: { get: async () => JSON.stringify(guardado), put: async () => { throw new Error('não deve gravar'); } } };
  const pedido = new Request('https://ponte.exemplo.invalid/v1/cofre', { headers: { origin: ORIGEM_PADRAO, authorization: CABECALHO } });
  const r = await atender(pedido, env, { agora: 1766224800 * 1000 });
  assert.equal(r.status, 200);
  assert.deepEqual((await r.json()).cofre, guardado);
});
