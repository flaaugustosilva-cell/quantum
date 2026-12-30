'use strict';
// P5: Conta QUANTUM de ponta a ponta. Dois aparelhos simulados (dois perfis do Chromium) falam com a PONTE REAL
// (ponte/worker.js, rodando aqui no Node) com o armazenamento KV simulado. Nenhuma rede externa, nenhuma chave.
// No repositório público a ponte não existe: o teste é pulado.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url'); // no Windows, import() não aceita "C:\\..."
const { chromium } = require('playwright');
const { servidor, FICTICIOS, MARCAS, abrirQ } = require('./apoio');

const WORKER = path.join(__dirname, '..', '..', '..', 'ponte', 'worker.js');
const PONTE = 'https://ponte-q.exemplo.invalid';
const CHAVES = Object.keys(FICTICIOS);

async function aparelho(nav, srv, env, w, inicial, dialogo = d => d.dismiss()) {
  const ctx = await nav.newContext({ viewport: { width: 390, height: 900 } });
  const p = await ctx.newPage();
  const erros = [], externos = [];
  p.on('pageerror', e => erros.push(e.message));
  p.on('dialog', dialogo);
  await p.addInitScript(ini => {
    if (sessionStorage.getItem('iniciado')) return;
    sessionStorage.setItem('iniciado', '1'); localStorage.clear();
    for (const [k, v] of Object.entries(ini)) localStorage.setItem(k, JSON.stringify(v));
  }, inicial);
  await p.route('**/*', async rota => {
    const r = rota.request(), u = r.url();
    if (u.startsWith(srv.url)) return rota.continue();
    if (!u.startsWith(PONTE)) { externos.push(u); return rota.abort(); }
    const h = r.headers();
    const pedido = new Request(u, { method: r.method(), headers: h, body: ['GET', 'HEAD', 'OPTIONS'].includes(r.method()) ? undefined : r.postData() || '' });
    let resp;
    try { resp = await w.atender(pedido, env); } catch (e) { return rota.abort(); } // teste sem rede
    return rota.fulfill({ status: resp.status, headers: Object.fromEntries(resp.headers), body: Buffer.from(await resp.arrayBuffer()) });
  });
  await p.goto(srv.url + '#estudar');
  await p.waitForFunction(() => window.__universidade && window.UPConta);
  // Ativa a ponte deste aparelho pelo botão Q (como o estudante faz) e devolve a impressão para autorizar na ponte.
  await abrirQ(p);
  await p.locator('#up-q #modo').click();
  await p.locator('#up-q #cfgUrl').fill(PONTE + '/');
  await p.locator('#up-q #cfgSalvar').click();
  await p.locator('#up-q #cfgImpressao').waitFor();
  const impressao = (await p.locator('#up-q #cfgImpressao').textContent()).trim();
  await p.keyboard.press('Escape');
  await p.evaluate(() => { const q = document.querySelector('#up-q'); const f = q && q.shadowRoot && q.shadowRoot.getElementById('fechar'); if (f) f.click(); });
  return { ctx, p, erros, externos, impressao };
}
const armazenado = p => p.evaluate(() => Object.fromEntries(Object.keys(localStorage).map(k => [k, localStorage.getItem(k)])));
const abrirCopia = p => p.evaluate(() => { const d = document.querySelector('.up-copia-conta'); if (d && !d.open) d.open = true; });
async function botao(p, acao) { await abrirCopia(p); await p.click(`#up-conta [data-conta="${acao}"]`); }
async function esperarMeta(p, cond) { await p.waitForFunction(c => { const m = JSON.parse(localStorage.getItem('up_conta_v1') || '{}'); return new Function('m', 'return ' + c)(m); }, cond, { timeout: 20000 }); }

test('conta: criar no celular, entrar no PC, receber os estudos cifrados e juntar; código errado não lê nada', { skip: !fs.existsSync(WORKER) && 'ponte ausente (repositório público)', timeout: 120000 }, async () => {
  const w = await import(pathToFileURL(WORKER).href);
  w._zerarContagens();
  const srv = await servidor(), nav = await chromium.launch();
  const kv = new Map();
  const env = { PONTE_LIGADA: 'sim', ORIGENS: srv.url.replace(/\/$/, ''), TOKENS_SHA256: '', LIMITE_POR_MINUTO: '100',
    COFRE: { get: async k => kv.get(k) ?? null, put: async (k, v) => { kv.set(k, v); } } };
  try {
    const cel = await aparelho(nav, srv, env, w, FICTICIOS);
    const pc = await aparelho(nav, srv, env, w, {});
    const intruso = await aparelho(nav, srv, env, w, {});
    env.TOKENS_SHA256 = `${cel.impressao},${pc.impressao},${intruso.impressao}`;

    // Celular: cria a conta, vê o código uma vez e envia a primeira cópia (cifrada).
    await cel.p.evaluate(() => window.__universidade.irPara('trilha'));
    await botao(cel.p, 'criar');
    const codigo = (await cel.p.locator('#up-conta [data-conta="codigo"]').textContent()).trim();
    assert.match(codigo, /^([A-Z2-9]{4}-){7}[A-Z2-9]{4}$/);
    await botao(cel.p, 'anotei');
    await esperarMeta(cel.p, 'm.versao && m.enviado');
    const guardado = kv.get('cofre/v1');
    assert.ok(guardado);
    for (const marca of ['FICTICIO', 'up_universidade_v1', 'contribuicao']) assert.ok(!guardado.includes(marca), 'a ponte não pode ver texto em claro: ' + marca);
    assert.equal(JSON.parse(guardado).dados.f, 'qc/1');

    // PC: entra com o código, recebe, toca em Atualizar e fica com os estudos do celular.
    await pc.p.evaluate(() => window.__universidade.irPara('trilha'));
    await botao(pc.p, 'entrar');
    await pc.p.fill('#up-conta [data-conta="campo"]', codigo.toLowerCase().replace(/-/g, ' '));
    await botao(pc.p, 'entrar-ok');
    await pc.p.waitForSelector('#up-conta [data-conta="aplicar"]', { timeout: 20000 });
    await Promise.all([pc.p.waitForEvent('load'), botao(pc.p, 'aplicar')]);
    await pc.p.waitForFunction(() => window.__universidade && window.UPConta);
    const st = await armazenado(pc.p);
    for (const k of CHAVES) assert.ok(MARCAS[k](JSON.parse(st[k])), 'estudo recebido em ' + k);
    // Depois de juntar, o PC envia a versão juntada (base = a do celular) e o celular a aceita sem conflito.
    await pc.p.evaluate(() => window.UPConta.sincronizar());
    await esperarMeta(pc.p, 'm.enviado && m.versao');
    const versaoPc = JSON.parse(kv.get('cofre/v1')).versao;
    await cel.p.evaluate(() => window.UPConta.sincronizar());
    await esperarMeta(cel.p, `m.versao === ${JSON.stringify(versaoPc)} || m.pendente === ${JSON.stringify(versaoPc)}`);

    // Código errado: não lê, avisa e não grava nada nos estudos.
    await intruso.p.evaluate(() => window.__universidade.irPara('trilha'));
    const antes = await armazenado(intruso.p);
    await botao(intruso.p, 'entrar');
    await intruso.p.fill('#up-conta [data-conta="campo"]', 'AAAA-AAAA-AAAA-AAAA-AAAA-AAAA-AAAA-AAAA');
    await botao(intruso.p, 'entrar-ok');
    await intruso.p.waitForSelector('[data-conta-msg="erro"]', { timeout: 20000 });
    assert.match(await intruso.p.textContent('[data-conta-msg="erro"]'), /outro código/);
    const depois = await armazenado(intruso.p);
    for (const k of CHAVES) assert.equal(depois[k], antes[k]);
    // Sem o código antigo, só um toque explícito troca a cópia central (a antiga era ilegível para este aparelho).
    const antiga = JSON.parse(kv.get('cofre/v1')).versao;
    await botao(intruso.p, 'substituir');
    await esperarMeta(intruso.p, 'm.enviado && m.versao');
    assert.notEqual(JSON.parse(kv.get('cofre/v1')).versao, antiga);
    // Sair da conta não apaga estudos nem a cópia central.
    await pc.p.evaluate(() => window.UPConta.sair());

    for (const a of [cel, pc, intruso]) { assert.deepEqual(a.erros, []); assert.deepEqual(a.externos, []); await a.ctx.close(); }
  } finally { await nav.close(); await srv.fechar(); }
});

test('P11: com a conta, o 💻 deixa um pedido cifrado na fila do PC; sem conta, só avisa', { skip: !fs.existsSync(WORKER) && 'ponte ausente (repositório público)', timeout: 120000 }, async () => {
  const w = await import(pathToFileURL(WORKER).href);
  w._zerarContagens();
  const srv = await servidor(), nav = await chromium.launch();
  const kv = new Map();
  const env = { PONTE_LIGADA: 'sim', ORIGENS: srv.url.replace(/\/$/, ''), TOKENS_SHA256: '', LIMITE_POR_MINUTO: '100',
    COFRE: { get: async k => kv.get(k) ?? null, put: async (k, v) => { kv.set(k, v); } } };
  try {
    let confirmar = false;
    let perderRecibo = false;
    const ponte = { async atender(req, ambiente) {
      const resultado = await w.atender(req, ambiente);
      if (perderRecibo && req.method === 'POST' && new URL(req.url).pathname === '/v1/fila') throw Error('recibo perdido');
      return resultado;
    } };
    const cel = await aparelho(nav, srv, env, ponte, FICTICIOS, d => confirmar ? d.accept() : d.dismiss());
    env.TOKENS_SHA256 = cel.impressao;
    const q = cel.p.locator('#up-q');
    // Sem conta: o botão fica escondido.
    await abrirQ(cel.p);
    assert.equal(await q.locator('#paraPC').isHidden(), true);
    assert.equal(await q.locator('#avisoPC').isHidden(), true);
    await cel.p.evaluate(() => { const f = document.querySelector('#up-q').shadowRoot.getElementById('fechar'); f.click(); });
    await cel.p.evaluate(() => window.__universidade.irPara('trilha'));
    await botao(cel.p, 'criar');
    const codigo = (await cel.p.locator('#up-conta [data-conta="codigo"]').textContent()).trim();
    await botao(cel.p, 'anotei');
    await esperarMeta(cel.p, 'm.versao && m.enviado');
    await abrirQ(cel.p);
    assert.match(await q.locator('#avisoPC').innerText(), /faça o pedido no computador/);
    assert.equal(await q.locator('#paraPC').getAttribute('aria-describedby'), 'avisoPC');
    await q.locator('#paraPC').click();  // campo vazio: só avisa
    assert.match(await q.locator('#log').innerText(), /Escreva o pedido para o PC/);
    await q.locator('#campo').fill('criar nota resumo_u03');
    await q.locator('#paraPC').click();
    await q.locator('#log >> text=Cancelado').waitFor();
    assert.equal(kv.has('fila/v1'), false);
    confirmar = true;
    await q.locator('#paraPC').click();
    await q.locator('#log >> text=Enviado ao PC').waitFor();
    const fila = JSON.parse(kv.get('fila/v1'));
    assert.equal(fila.length, 1);
    assert.ok(!kv.get('fila/v1').includes('resumo_u03'), 'a ponte não vê o pedido em claro');
    const claro = await cel.p.evaluate(async ([b, c]) => window.UPConta.decifrar(b, await window.UPConta.derivarChave(c)), [fila[0].dados, codigo]);
    assert.equal(JSON.parse(claro).pedido, 'criar nota resumo_u03');
    await q.locator('#campo').fill('Clique no gráfico para interpretar os dados');
    perderRecibo = true;
    await q.locator('#paraPC').click();
    await q.locator('#log >> text=Não recebi a confirmação').waitFor();
    assert.equal(JSON.parse(kv.get('fila/v1')).length, 2);
    perderRecibo = false;
    await cel.p.evaluate(() => window.dispatchEvent(new Event('online')));
    await q.locator('#paraPC').click();
    assert.equal(await q.locator('#campo').inputValue(), 'Clique no gráfico para interpretar os dados');
    assert.equal(JSON.parse(kv.get('fila/v1')).length, 2);
    assert.deepEqual(cel.erros, []); assert.deepEqual(cel.externos, []);
    await cel.ctx.close();
  } finally { await nav.close(); await srv.fechar(); }
});

test('sincronizar sem duplicar: concluir e revisar no PC sem rede, voltar a rede, receber no celular e repetir', { skip: !fs.existsSync(WORKER) && 'ponte ausente (repositório público)', timeout: 120000 }, async () => {
  const w = await import(pathToFileURL(WORKER).href);
  w._zerarContagens();
  const srv = await servidor(), nav = await chromium.launch();
  const kv = new Map();
  let semRede = false, envios = 0;
  const env = { PONTE_LIGADA: 'sim', ORIGENS: srv.url.replace(/\/$/, ''), TOKENS_SHA256: '', LIMITE_POR_MINUTO: '1000',
    COFRE: { get: async k => kv.get(k) ?? null, put: async (k, v) => { envios++; kv.set(k, v); } } };
  const rede = { atender: (p, e) => { if (semRede) throw new Error('sem rede'); return w.atender(p, e); } };
  const COD = 'M01.U02', U = 'up_universidade_v1';
  const inicial = JSON.parse(JSON.stringify(FICTICIOS));
  inicial[U].un[COD] = { aval: {}, conclusao: null, revisoes: [], passo: 0, proxima: '' }; // só aberta
  const sinc = a => a.p.evaluate(() => window.UPConta.sincronizar());
  const uni = async a => JSON.parse((await armazenado(a.p))[U]);
  const receber = async a => {
    const r = await sinc(a);
    if (r.estado !== 'recebida') return r.estado;
    await Promise.all([a.p.waitForEvent('load'), a.p.evaluate(() => { window.UPConta.aplicarRecebida(); })]);
    await a.p.waitForFunction(() => window.__universidade && window.UPConta);
    return 'juntou';
  };
  try {
    const cel = await aparelho(nav, srv, env, rede, inicial), pc = await aparelho(nav, srv, env, rede, inicial);
    env.TOKENS_SHA256 = `${cel.impressao},${pc.impressao}`;
    const codigo = await cel.p.evaluate(async () => { const c = window.UPConta.novoCodigo(); await window.UPConta.ativar(c); return c; });
    await pc.p.evaluate(c => window.UPConta.ativar(c), codigo);
    assert.equal((await sinc(cel)).estado, 'ok');
    await receber(pc);

    const cofreAntigo = kv.get('cofre/v1');
    // PC sem rede: conclui a unidade e muda o estado de uma contribuição; a sincronização falha e o app é fechado.
    semRede = true;
    await pc.p.evaluate(([k, cod]) => {
      const s = JSON.parse(localStorage.getItem(k));
      Object.assign(s.un[cod], { conclusao: { data: '2000-01-05' }, passo: 1, proxima: '2000-01-13', revisoes: [{ data: '2000-01-06', resultado: 'retida', nota: 'FICTICIO-REV-PC', etapa: 0 }] });
      Object.assign(s.contrib['M01.U01'][0], { estado: 'Auditado', historico: [{ data: '2000-01-05', de: 'Pendente' }] });
      window.UPNucleo.congelar(); localStorage.setItem(k, JSON.stringify(s));
    }, [U, COD]);
    assert.equal((await sinc(pc)).estado, 'rede');
    await pc.p.reload(); await pc.p.waitForFunction(() => window.__universidade && window.UPConta);
    assert.equal((await sinc(pc)).estado, 'rede');
    semRede = false;

    // Rede de volta: o PC envia, o celular junta; repetir várias vezes não muda mais nada.
    await receber(pc);
    assert.equal(await receber(cel), 'juntou');
    for (let i = 0; i < 3; i++) for (const a of [pc, cel]) await receber(a);
    const envios0 = envios, antes = [await uni(cel), await uni(pc)];
    for (let i = 0; i < 3; i++) for (const a of [pc, cel]) assert.equal(await receber(a), 'ok');
    assert.equal(envios, envios0, 'aparelhos em dia não ficam trocando cópias iguais');
    assert.deepEqual([await uni(cel), await uni(pc)].map(x => [x.un, x.contrib]), antes.map(x => [x.un, x.contrib]));
    // Se a cópia central voltar a uma versão antiga (corrida na ponte), quem tem mais a completa de novo.
    kv.set('cofre/v1', cofreAntigo);
    await receber(pc);
    assert.ok(envios > envios0, 'o que falta na cópia central volta a subir');
    for (const u of antes) {
      assert.deepEqual(u.un[COD].conclusao, { data: '2000-01-05' });
      assert.equal(u.un[COD].proxima, '2000-01-13'); assert.equal(u.un[COD].passo, 1);
      assert.deepEqual(u.un[COD].revisoes.map(x => x.nota), ['FICTICIO-REV-PC']);
      assert.deepEqual(u.contrib['M01.U01'].map(x => x.estado), ['Auditado']);
      assert.ok(MARCAS[U](u));
    }
    for (const a of [cel, pc]) { assert.deepEqual(a.erros, []); assert.deepEqual(a.externos, []); await a.ctx.close(); }
  } finally { await nav.close(); await srv.fechar(); }
});

test('continuidade: edições ao mesmo tempo, resposta perdida, volta da internet, aparelho revogado e mesma unidade nos dois', { skip: !fs.existsSync(WORKER) && 'ponte ausente (repositório público)', timeout: 120000 }, async () => {
  const w = await import(pathToFileURL(WORKER).href);
  w._zerarContagens();
  const srv = await servidor(), nav = await chromium.launch();
  const kv = new Map();
  let semRede = false, antesDoEnvio = null, perderResposta = false;
  const env = { PONTE_LIGADA: 'sim', ORIGENS: srv.url.replace(/\/$/, ''), TOKENS_SHA256: '', LIMITE_POR_MINUTO: '1000',
    COFRE: { get: async k => kv.get(k) ?? null, put: async (k, v) => { kv.set(k, v); } } };
  const rede = { atender: async (p, e) => {
    if (semRede) throw new Error('sem rede');
    if (p.method === 'POST' && antesDoEnvio) { const f = antesDoEnvio; antesDoEnvio = null; await f(); }
    const r = await w.atender(p, e);
    if (p.method === 'POST' && perderResposta) { perderResposta = false; throw new Error('a resposta não chegou'); }
    return r;
  } };
  const U = 'up_universidade_v1', A = 'M01.U02', B = 'M01.U03';
  const nova = { aval: {}, conclusao: null, revisoes: [], passo: 0, proxima: '' };
  const inicial = JSON.parse(JSON.stringify(FICTICIOS));
  Object.assign(inicial[U].un, { [A]: { ...nova }, [B]: { ...nova } });
  const pronto = p => p.waitForFunction(() => window.__universidade && window.UPConta);
  const sinc = a => a.p.evaluate(async () => (await window.UPConta.sincronizar()).estado);
  const uni = async a => JSON.parse((await armazenado(a.p))[U]);
  const central = () => JSON.parse(kv.get('cofre/v1')).versao;
  const sinal = a => a.p.locator('#sinc').evaluate(e => ({ nivel: e.dataset.nivel, texto: e.title, visivel: !e.hidden }));
  const juntar = async a => { await Promise.all([a.p.waitForEvent('load'), a.p.evaluate(() => { window.UPConta.aplicarRecebida(); })]); await pronto(a.p); };
  const concluir = async (a, cod, nota) => {
    await a.p.evaluate(([k, c, n]) => {
      const s = JSON.parse(localStorage.getItem(k));
      Object.assign(s.un[c], { conclusao: { data: '2000-02-01' }, passo: 2, proxima: '2000-02-09', revisoes: [{ data: '2000-02-02', resultado: 'retida', nota: n, etapa: 0 }] });
      window.UPNucleo.congelar(); localStorage.setItem(k, JSON.stringify(s));
    }, [U, cod, nota]);
    await a.p.reload(); await pronto(a.p);
  };
  try {
    const cel = await aparelho(nav, srv, env, rede, inicial), pc = await aparelho(nav, srv, env, rede, inicial);
    env.TOKENS_SHA256 = `${cel.impressao},${pc.impressao}`;
    assert.equal((await sinal(cel)).visivel, false, 'sem conta, o cabeçalho não muda');
    const codigo = await cel.p.evaluate(async () => { const c = window.UPConta.novoCodigo(); await window.UPConta.ativar(c); return c; });
    await pc.p.evaluate(c => window.UPConta.ativar(c), codigo);
    assert.equal(await sinc(cel), 'ok');
    if (await sinc(pc) === 'recebida') { await juntar(pc); await sinc(pc); }
    if (await sinc(cel) === 'recebida') { await juntar(cel); await sinc(cel); }
    assert.equal((await sinal(cel)).nivel, 'ok');

    // 1. Os dois estudam unidades diferentes; o celular envia no meio do envio do PC. O PC relê sozinho e avisa.
    await concluir(cel, A, 'FICTICIO-CEL'); await concluir(pc, B, 'FICTICIO-PC');
    let doCelular;
    antesDoEnvio = async () => { doCelular = await sinc(cel); };
    assert.equal(await sinc(pc), 'recebida', 'sem precisar tocar em Sincronizar de novo');
    assert.equal(doCelular, 'ok');
    assert.deepEqual(await sinal(pc), { nivel: 'novo', texto: 'Chegaram estudos', visivel: true });
    assert.equal((await uni(pc)).un[A].conclusao, null, 'nada é juntado sem o toque');
    await juntar(pc); assert.equal(await sinc(pc), 'ok');
    assert.equal(await sinc(cel), 'recebida'); await juntar(cel); assert.equal(await sinc(cel), 'ok');
    for (const a of [cel, pc]) {
      const u = await uni(a);
      assert.deepEqual([A, B].map(c => u.un[c].revisoes.map(x => x.nota)), [['FICTICIO-CEL'], ['FICTICIO-PC']]);
      assert.ok(MARCAS[U](u));
    }
    // A mesma unidade aparece como próxima nos dois aparelhos.
    const continuar = a => a.p.evaluate(() => window.UPContinuar.atual());
    assert.deepEqual(await continuar(pc), await continuar(cel));
    assert.ok((await continuar(pc)).codigo);

    // 2. A ponte guardou, mas a resposta se perdeu: o reenvio não duplica nada.
    await cel.p.evaluate(k => { const s = JSON.parse(localStorage.getItem(k)); s.un['M01.U02'].passo = 3; window.UPNucleo.congelar(); localStorage.setItem(k, JSON.stringify(s)); }, U);
    await cel.p.reload(); await pronto(cel.p);
    perderResposta = true;
    assert.equal(await sinc(cel), 'rede');
    assert.equal((await sinal(cel)).nivel, 'espera');
    assert.equal(await sinc(cel), 'ok');
    const depoisDoReenvio = central();
    assert.equal(await sinc(cel), 'ok'); assert.equal(central(), depoisDoReenvio);
    assert.deepEqual((await uni(cel)).un[A].revisoes.map(x => x.nota), ['FICTICIO-CEL']);

    // 3. Sem internet o sinal espera; quando ela volta, o envio acontece sozinho.
    if (await sinc(pc) === 'recebida') { await juntar(pc); await sinc(pc); }
    await pc.p.evaluate(k => { const s = JSON.parse(localStorage.getItem(k)); s.un['M01.U03'].passo = 4; window.UPNucleo.congelar(); localStorage.setItem(k, JSON.stringify(s)); }, U);
    semRede = true;
    await pc.p.reload(); await pronto(pc.p);
    assert.equal(await sinc(pc), 'rede');
    assert.match((await sinal(pc)).texto, /envio depois/);
    const antes = central();
    semRede = false;
    await pc.p.evaluate(() => window.dispatchEvent(new Event('online')));
    await pc.p.waitForFunction(() => document.getElementById('sinc').dataset.nivel === 'ok');
    assert.notEqual(central(), antes);

    // 4. Aparelho revogado: não lê nem grava na ponte, avisa e mantém os estudos dele.
    env.TOKENS_SHA256 = cel.impressao;
    const estudos = (await uni(pc)).un, cofre = kv.get('cofre/v1');
    assert.equal(await sinc(pc), 'ponte');
    assert.equal((await sinal(pc)).nivel, 'atencao');
    await pc.p.click('#sinc');
    await pc.p.locator('.up-copia-conta[open] [data-conta-msg="erro"]', { hasText: 'não está autorizado' }).waitFor();
    assert.match(await pc.p.locator('[data-versao-app]').textContent(), /^Universidade \d+\.\d+$/);
    assert.deepEqual((await uni(pc)).un, estudos); assert.equal(kv.get('cofre/v1'), cofre);

    for (const a of [cel, pc]) { assert.deepEqual(a.erros, []); assert.deepEqual(a.externos, []); await a.ctx.close(); }
  } finally { await nav.close(); await srv.fechar(); }
});

test('dois conflitos param o envio e uma aba ultrapassada não tenta de novo', async () => {
  const nav = await chromium.launch(), srv = await servidor();
  try {
    for (const atrasar of [false, true]) {
      const operacoes = [];
      const ponte = { atender: async pedido => {
        operacoes.push(pedido.method);
        if (pedido.method === 'GET') return Response.json({ cofre: null });
        if (atrasar) await a.p.evaluate(() => {
          localStorage.setItem('up_universidade_v1', JSON.stringify({ alterado: true }));
          window.dispatchEvent(new StorageEvent('storage', { key: 'up_universidade_v1' }));
        });
        return Response.json({ erro: 'conflito' }, { status: 409 });
      } };
      const a = await aparelho(nav, srv, {}, ponte, FICTICIOS);
      const estado = await a.p.evaluate(async () => {
        await UPConta.ativar(UPConta.novoCodigo());
        return (await UPConta.sincronizar()).estado;
      });
      assert.deepEqual(operacoes, atrasar ? ['GET', 'POST'] : ['GET', 'POST', 'GET', 'POST']);
      assert.equal(estado, atrasar ? 'parada' : 'conflito');
      assert.deepEqual(a.externos, []);
      assert.deepEqual(a.erros, []);
      await a.ctx.close();
    }
  } finally { await nav.close(); await srv.fechar(); }
});
