// Q1.1: ponta a ponta SEM rede e SEM contas: o app real (Chromium) fala com o CÓDIGO REAL da ponte (worker.js,
// rodando aqui dentro), e a ponte fala com uma Groq SIMULADA. Cobre o roteiro de validação (docs/q1_1_validacao.md)
// no que dá para automatizar. NÃO prova que a Cloudflare, a Groq ou o Android de verdade funcionam.
// Precisa do Playwright instalado em ../universidade (o CI instala antes). Sem ele, o teste é pulado.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { atender, _zerarContagens } from '../worker.js';

const requireApp = createRequire(new URL('../../universidade/package.json', import.meta.url));
let chromium, apoio;
try { ({ chromium } = requireApp('playwright')); apoio = requireApp('./testes/navegador/apoio.js'); } catch (e) { chromium = null; }

const PONTE = 'https://ponte-e2e.exemplo.invalid';
const CHAVE_FALSA = 'chave-simulada-nao-e-real';

function groqFalsa() {
  const chamadas = [];
  const fila = [];
  const buscar = async (url, init) => {
    // Como o Workers real sem a flag fetch_redirect_error (a causa da falha de 18/12/2026).
    if (init.redirect === 'error') throw new TypeError('redirect "error" requires the fetch_redirect_error compatibility flag');
    if (url.endsWith('/models')) return new Response(JSON.stringify({ data: [{ id: 'openai/gpt-oss-120b' }, { id: 'openai/gpt-oss-20b' }] }), { status: 200 });
    const corpo = JSON.parse(init.body);
    chamadas.push({ url, corpo, auth: init.headers.authorization });
    const r = fila.shift() || {};
    if (r.atraso) await new Promise(ok => setTimeout(ok, r.atraso));
    if (r.status) return new Response('{}', { status: r.status, headers: r.cabecalhos || {} });
    const ultima = corpo.messages.at(-1).content;
    return new Response(JSON.stringify({ choices: [{ message: { content: r.texto || `Resposta ${chamadas.length} sobre: ${ultima}` } }],
      usage: { prompt_tokens: 10, completion_tokens: 5 } }), { status: 200, headers: { 'x-ratelimit-limit-requests': '100', 'x-ratelimit-remaining-requests': String(100 - chamadas.length) } });
  };
  return { buscar, chamadas, fila };
}

test('Q1.1 ponta a ponta: app real → ponte real → Groq simulada (roteiro de validação)', { skip: !chromium && 'Playwright não instalado em universidade/' }, async () => {
  _zerarContagens();
  const srv = await apoio.servidor();
  const origemApp = new URL(srv.url).origin;
  const env = { PONTE_LIGADA: 'nao', GROQ_API_KEY: CHAVE_FALSA, ORIGENS: origemApp, TOKENS_SHA256: '' };
  const groq = groqFalsa();
  let nav;
  try {
    nav = await chromium.launch();
    const ctx = await nav.newContext({ viewport: { width: 360, height: 740 } });
    const p = await ctx.newPage();
    await p.addInitScript(ini => {
      if (sessionStorage.getItem('iniciado')) return;
      sessionStorage.setItem('iniciado', '1');
      for (const [k, v] of Object.entries(ini)) localStorage.setItem(k, JSON.stringify(v));
    }, apoio.FICTICIOS);
    const externos = [];
    await p.route('**/*', async rota => {
      const r = rota.request();
      if (r.url().startsWith(srv.url)) return rota.continue();
      if (!r.url().startsWith(PONTE)) { externos.push(r.url()); return rota.abort(); }
      const pedido = new Request(r.url(), { method: r.method(), headers: r.headers(), body: ['GET', 'HEAD', 'OPTIONS'].includes(r.method()) ? undefined : r.postData() });
      const resp = await atender(pedido, env, { buscar: groq.buscar });
      const cab = {}; resp.headers.forEach((v, k) => { cab[k] = v; });
      return rota.fulfill({ status: resp.status, headers: cab, body: Buffer.from(await resp.arrayBuffer()) });
    });
    const q = (s, o) => p.locator('#up-q ' + s, o);
    const registros = () => p.evaluate(() => Object.fromEntries(Object.keys(localStorage).filter(k => k.startsWith('up_')).map(k => [k, localStorage.getItem(k)])));
    const testar = async () => {
      await q('#cfgTestar').click();
      await p.waitForFunction(() => { const t = document.querySelector('#up-q').shadowRoot.querySelector('#cfgEstado').textContent; return t && !/Testando|Conferindo/.test(t); });
      return q('#cfgEstado').innerText();
    };
    const perguntar = async texto => { await q('#campo').fill(texto); await q('#buscar').click(); };
    const ultimaIA = () => q('#log .ia').last().innerText();

    await p.goto(srv.url + '#estudar');
    const antes = await registros();
    await p.evaluate(() => window.UPQ.abrir());
    await q('#modo').click();

    // Configuração: o celular gera a chave; a impressão é "colada" na ponte (aqui, no env).
    await q('#cfgUrl').fill(PONTE);
    await q('#cfgSalvar').click();
    await q('#cfgImpressao').waitFor();
    assert.match(await testar(), /não reconhece este aparelho/);
    env.TOKENS_SHA256 = await q('#cfgImpressao').innerText();
    assert.match(await testar(), /Falta ligar/);
    env.PONTE_LIGADA = 'sim';
    assert.match(await testar(), /Tudo pronto/);
    assert.equal(groq.chamadas.length, 0, 'testar só lista os modelos: não gera texto nem manda pergunta');

    // 1. Primeira resposta generativa, com prévia e confirmação.
    await perguntar('O que é um argumento válido?');
    assert.match(await q('#previaTexto').innerText(), /sua pergunta[\s\S]*Não vai: seu progresso/);
    assert.equal(groq.chamadas.length, 0, 'nada sai antes de confirmar');
    await q('#enviar').click();
    await q('#log .ia').first().waitFor();
    assert.match(await ultimaIA(), /Resposta 1 sobre: O que é um argumento válido\?/);
    assert.equal(groq.chamadas[0].auth, 'Bearer ' + CHAVE_FALSA);
    assert.match(groq.chamadas[0].corpo.messages[0].content, /<trecho>/);

    // 2. Continuidade: a segunda pergunta leva a primeira troca.
    await perguntar('E um exemplo?');
    await q('#previaSempre').check();
    await q('#enviar').click();
    await q('#log .ia').nth(1).waitFor();
    const msgs2 = groq.chamadas[1].corpo.messages.map(m => m.role + ':' + m.content.slice(0, 30));
    assert.deepEqual(msgs2.slice(1), ['user:O que é um argumento válido?', 'assistant:Resposta 1 sobre: O que é um a', 'user:E um exemplo?']);

    // 3. Cancelamento: nova conversa volta a pedir prévia; cancelar não envia.
    await apoio.menu(p, '#nova');
    await perguntar('Pergunta cancelada');
    await q('#cancelar').click();
    assert.equal(groq.chamadas.length, 2);

    // 4. Troca de conversa: depois de "Nova conversa" a IA não recebe o histórico antigo.
    await perguntar('Do zero');
    await q('#enviar').click();
    await q('#log .ia').nth(2).waitFor();
    assert.equal(groq.chamadas[2].corpo.messages.length, 2);

    // 5. Parar: resposta tardia é descartada.
    groq.fila.push({ atraso: 800, texto: 'RESPOSTA TARDIA' });
    await perguntar('Demora');
    await q('#enviar').click();
    await q('#parar').click();
    await p.waitForTimeout(1200);
    assert.doesNotMatch(await q('#log').innerText(), /RESPOSTA TARDIA/);

    // 6. Limite por minuto da Groq vira mensagem clara.
    groq.fila.push({ status: 429, cabecalhos: { 'retry-after': '20' } });
    await perguntar('Limite');
    await q('#enviar').click();
    await q('#log p', { hasText: '20 segundos' }).waitFor();

    // 7. Sem internet: responde pela consulta local, sem rede.
    const n = groq.chamadas.length;
    await ctx.setOffline(true);
    await perguntar('crença');
    assert.match(await q('#log').innerText(), /Sem internet agora/);
    await ctx.setOffline(false);
    assert.equal(groq.chamadas.length, n);

    // 8. Revogação: tirar a impressão da ponte corta o aparelho na hora.
    env.TOKENS_SHA256 = '';
    await perguntar('Depois da revogação');
    await q('#enviar').click();
    await q('#log p', { hasText: 'não está autorizado' }).waitFor();
    assert.equal(groq.chamadas.length, n);

    // 9. Registros acadêmicos intactos; nada saiu para outros endereços; nada do estudante foi à Groq.
    assert.deepEqual(await registros(), antes);
    assert.deepEqual(externos, []);
    assert.doesNotMatch(JSON.stringify(groq.chamadas.map(c => c.corpo)), /FICTICIO|4321|up_/);
    // 10. Independência do notebook: este teste não usa nada do QUANTUM em Python; só app + ponte + provedor.
  } finally {
    try { if (nav) await nav.close(); } finally { await srv.fechar(); }
  }
});
