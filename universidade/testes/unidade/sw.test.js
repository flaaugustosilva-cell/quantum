// P3 (20/12/2026): atualização segura do app instalado (PC e celular). Sem navegador (com navegador: sem-internet.test.js).
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');

const RAIZ = path.join(__dirname, '..', '..');
const ler = r => fs.readFileSync(path.join(RAIZ, r), 'utf8');
const html = ler('index.html'), sw = ler('sw.js');
const ASSETS = JSON.parse(/const ASSETS = (\[.*?\]);/s.exec(sw)[1]);

test('o nome do cache muda quando muda a página ou qualquer arquivo sem ?v= da lista', () => {
  const h = crypto.createHash('sha256').update(html, 'utf8');
  for (const a of ASSETS.filter(x => !x.includes('?v=') && !['./', './index.html', './caderno/'].includes(x))) h.update(fs.readFileSync(path.join(RAIZ, a)));
  assert.match(sw, new RegExp(`const CACHE = 'universidade-${h.digest('hex').slice(0, 10)}';`));
});

test('todo arquivo que o app carrega está na lista guardada para uso sem internet, com a mesma versão, e todos existem', () => {
  const refs = [...html.matchAll(/(?:src|href)="(\.?\/?[^"?#:]+\.(?:js|css|json|png|webmanifest)(?:\?[^"]*)?)"/g)].map(m => './' + m[1].replace(/^\.\//, ''));
  assert.ok(refs.length > 20);
  for (const r of new Set(refs)) assert.ok(ASSETS.includes(r), 'falta no service worker: ' + r);
  assert.equal(new Set(ASSETS).size, ASSETS.length, 'arquivo repetido');
  for (const a of ASSETS) if (a !== './') assert.ok(fs.existsSync(path.join(RAIZ, a.split('?')[0])), 'arquivo inexistente: ' + a);
  for (const a of ASSETS.filter(x => x.includes('?v='))) {
    const [arq, v] = a.split('?v=');
    assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(RAIZ, arq))).digest('hex').slice(0, 10), v, 'versão errada: ' + arq);
  }
});

test('a página vem da rede com prazo, só do próprio site, e a versão nova entra inteira antes de a antiga sair', () => {
  assert.match(sw, /fetch\(pedido, \{ cache: 'no-store' \}\)/);
  assert.match(sw, /Promise\.race\(\[rede, espera\]\)/);
  assert.match(sw, /url\.origin !== location\.origin\) return/);
  assert.match(sw, /c\.addAll\(ASSETS/);
  assert.doesNotMatch(sw, /\.put\(/, 'nenhum arquivo avulso entra no cache');
  assert.match(sw, /k !== CACHE && PREFIXOS\.some/, 'não apaga cache de outro site do mesmo endereço');
});
