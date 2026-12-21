// Uso: node exemplos.cjs. Confere a leitura dos exemplos que respondem sem confirmação.
'use strict';
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path');
const { interpretar, explicar } = require('./consulta-aula.js');
const lista = eval(/const EXEMPLOS = (\[.*?\]);/s.exec(fs.readFileSync(path.join(__dirname, 'pagina.js'), 'utf8'))[1]);
require('./aula-exemplo.js');
const aula = globalThis.AULA_EXEMPLO, id = t => (explicar(aula, t) || { premissas: [{}] }).premissas[0].id;
assert.deepEqual(lista.map(id), [undefined, undefined, 'c-frequencia', undefined]);
assert.deepEqual(['O que é comprimento de onda?', 'explique o que é uma onda', 'O que significa Hz?', 'Defina período', 'O que é λ?', 'o que é a velocidade da onda'].map(id),
  ['c-comprimento', 'c-onda', 'c-hertz', 'c-periodo', 'c-comprimento', 'c-velocidade']);
assert.equal(id('O que é fóton?'), undefined);
// Nenhuma pergunta de conta já usada pode virar explicação.
for (const f of ['../../benchmarks/ondas/desenvolvimento.json', '../../benchmarks/ondas/avaliacao.json', 'casos-novos.json', 'casos-v2.json'])
  for (const c of JSON.parse(fs.readFileSync(path.join(__dirname, f), 'utf8'))) for (const p of c.passos) if (p.perguntar) assert.equal(explicar(aula, p.perguntar), null, p.perguntar);
assert.deepEqual(lista.filter(t => !id(t)).map(interpretar), [
  { alvo: 'l', forma: 'valor', momento: 'inicial', mudancas: [] },
  { alvo: 'l', forma: 'fator', momento: 'final', mudancas: [{ grandeza: 'f', fator: '2' }] },
  { alvo: 'l', forma: 'valor', momento: 'final', mudancas: [{ grandeza: 'f', momento: 'final', valor: '10', unidade: 'Hz' }] }
]);
console.log('exemplos: ' + lista.length + ' ok');
