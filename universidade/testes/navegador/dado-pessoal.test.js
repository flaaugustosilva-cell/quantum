'use strict';
// 23/12/2026: dado pessoal evidente sempre abre a prévia com aviso, mesmo com "Não perguntar de novo nesta conversa".
// Todos os dados abaixo são inventados; o endereço termina em número, que não existe, porque o App público não pode ter e-mail. Ponte simulada: nenhuma rede real.
const test = require('node:test');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { servidor, abrirQ } = require('./apoio');
const PONTE = 'https://ponte-q.exemplo.invalid';

const COM_DADO = [
  ['minha senha do banco é 4321', 'uma senha'], ['senha: girassol', 'uma senha'], ['token: abc123', 'uma senha ou chave'], ['a senha é gira@sol', 'uma senha'], ['a chave é gsk_abcdefgh12345', 'uma senha ou chave'],
  ['Seu código do WhatsApp: 123-456', 'um código'], ['código de verificação 884213', 'um código'],
  ['Código de uso único do banco 482913', 'um código'], ['código por SMS 482 913', 'um código'], ['meu código é 4829', 'um código'], ['884213 é o código do banco', 'um código'], ['884213 é sua confirmação', 'um código'], ['884213 é o código', 'um código'], ['123456 é seu código', 'um código'], ['482913 é o seu código Nubank', 'um código'], ['código de segurança do cartão 123', 'um código'],
  ['escreva para ana.teste@exemplo.1', 'um e-mail'], ['o CPF 123.456.789-09 está certo?', 'um CPF'], ['cpf 12345678909', 'um CPF'], ['cpf 123 456 789 09', 'um CPF'],
  ['ligue para (11) 98765-4321', 'um telefone'], ['ligue para (11) 9 8765-4321', 'um telefone'], ['meu número é 11987654321', 'um telefone'], ['ligue 98765–4321', 'um telefone'],
];
const SEM_DADO = [
  'Por que o lápis parece torto na água?', 'O que faz uma senha ser segura?', 'O que é o código genético de 64 códons?',
  'O Código Penal de 1940 ainda vale?', 'O Código Civil de 2002 mudou o quê?', 'O código Morse surgiu em 1837?', 'O Código Comercial de 1850 mudou?', 'O eclipse de 1919 foi a confirmação da relatividade?', 'Como funciona o código de barras 7891234?', 'O que é um código em Python?', 'A luz anda a 299792458 m/s?', 'Quanto é 1234,5678 vezes 100000?',
  'Leia o capítulo 12 1914-1918.', 'O que houve entre 1914-1918 e 1939-1945?', 'A população passou de 203 080 756 pessoas?', 'Calcule 6,022 x 10^23 dividido por 12.',
];

test('dado pessoal: abre a prévia com aviso; pergunta comum segue direto', async () => {
  const srv = await servidor(); let nav;
  try {
    nav = await chromium.launch();
    const p = await nav.newPage({ viewport: { width: 360, height: 740 } });
    p.setDefaultTimeout(8000);
    const pedidos = [];
    await p.route('**/*', r => {
      const u = r.request().url();
      if (u.startsWith(srv.url)) return r.continue();
      if (!u.startsWith(PONTE)) return r.abort();
      pedidos.push(JSON.parse(r.request().postData()));
      return r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' },
        body: JSON.stringify({ versao: 'qp/1', resposta: 'Resposta simulada.', modelo: 'x' }) });
    });
    const q = s => p.locator('#up-q ' + s);
    const perguntar = async t => { await q('#campo').fill(t); await q('#buscar').click(); };
    const chegou = async n => { for (let i = 0; i < 80 && pedidos.length < n; i++) await p.waitForTimeout(50); assert.equal(pedidos.length, n); await q('#parar').waitFor({ state: 'hidden' }); };
    await p.goto(srv.url + '#estudar');
    await abrirQ(p);
    await q('#modo').click();
    await q('#cfgUrl').fill(PONTE + '/'); await q('#cfgSalvar').click(); await q('#cfgImpressao').waitFor();

    await perguntar('O que é refração?');
    assert.equal(await q('#previaAviso').count(), 0);
    await q('#previaSempre').check(); await q('#enviar').click(); await chegou(1);

    for (const [t, tipo] of COM_DADO) {
      await perguntar(t);
      await q('#previa').waitFor();
      assert.ok((await q('#previaAviso').innerText()).includes(tipo), t);
      await q('#cancelar').click();
      assert.equal(pedidos.length, 1, t);
    }
    let n = 1;
    for (const t of SEM_DADO) { await perguntar(t); await chegou(++n); }
    // Dado autorizado uma vez continua na conversa: a pergunta seguinte também avisa.
    await perguntar(COM_DADO[0][0]); await q('#enviar').click(); await chegou(++n);
    await perguntar('O que é refração?');
    await q('#previa').waitFor();
    assert.match(await q('#previaAviso').innerText(), /uma senha ou chave numa pergunta anterior/);
    await q('#cancelar').click();
    assert.equal(pedidos.length, n);
  } finally { await nav?.close(); await srv.fechar(); }
});
