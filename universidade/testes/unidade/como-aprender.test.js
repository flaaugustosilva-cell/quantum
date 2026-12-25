'use strict';
// 25/12/2026: conteúdo de "Como aprender melhor" e do aquecimento da Universidade.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const RAIZ = path.join(__dirname, '..', '..'), ctx = { window: {} };
vm.createContext(ctx);
const ler = f => vm.runInContext(fs.readFileSync(path.join(RAIZ, 'conteudo', f), 'utf8'), ctx);
ler('como-aprender.js');
fs.readdirSync(path.join(RAIZ, 'conteudo/percursos')).filter(f => f.endsWith('.js')).sort().forEach(f => ler('percursos/' + f));
const { UP_AQUECIMENTO: AQ, UP_COMO_APRENDER: CA, UP_PERCURSOS: PS } = ctx.window;

test('como aprender: cada dica é curta, tem fonte cadastrada e com link seguro', () => {
  assert.ok(CA.dicas.length >= 5);
  const usadas = new Set();
  for (const d of CA.dicas) {
    assert.ok(d.titulo && d.fontes.length, d.titulo);
    for (const frase of d.texto.split(/(?<=[.?!])\s+/)) assert.ok(frase.split(/\s+/).length <= 24, frase);
    for (const f of d.fontes) { assert.ok(CA.fontes[f], f); usadas.add(f); }
  }
  assert.deepEqual(Object.keys(CA.fontes).filter(f => !usadas.has(f)), []);
  for (const f of Object.values(CA.fontes)) { assert.match(f.link, /^https:\/\//); assert.match(f.nome, /20\d\d/); }
});

test('aquecimento: cada id aponta para uma pergunta de aula com três opções, resposta e explicação', () => {
  for (const [cod, ids] of Object.entries(AQ)) {
    const p = PS.find(x => x.codigo === cod); assert.ok(p, cod);
    const itens = p.passos.filter(s => /-aula$/.test(s.id)).flatMap(s => (s.itens || []).concat((s.blocos || []).flatMap(b => b.itens || [])));
    const comId = id => itens.filter(x => x.id === id && x.opcoes && x.opcoes.length > 2);
    for (const id of ids) {
      const it = comId(id).find(x => !x.palpite); assert.ok(it, `${cod} ${id}`);
      assert.ok(it.opcoes.some(o => o[0] === it.certo) && it.exp, `${cod} ${id}`);
      assert.doesNotMatch(it.texto, /ess[ae]s? (números|dois|duas|caso|teste)/i, `${cod} ${id} depende do texto em volta`);
    }
  }
});
