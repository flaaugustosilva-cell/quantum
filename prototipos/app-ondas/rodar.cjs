// Uso: node rodar.cjs <casos.json>. Roda os casos no JavaScript e imprime as respostas; a correção é do conferir.py.
'use strict';
const fs = require('node:fs');
// Rede e gravação ausentes de propósito: qualquer uso quebra a execução.
for (const n of ['fetch', 'XMLHttpRequest', 'WebSocket', 'localStorage', 'sessionStorage', 'indexedDB'])
  Object.defineProperty(globalThis, n, { configurable: true, get() { throw new Error('proibido: ' + n); } });
const { consultar } = require('./consulta-aula.js');
const saida = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')).map(caso => {
  const todas = [...caso.evidencias], fora = [], respostas = [];
  for (const p of caso.passos) {
    if ('perguntar' in p) respostas.push(consultar({ versao: 1, evidencias: todas }, p.perguntar, fora));
    else if ('retirar' in p) fora.push(p.retirar);
    else if ('substituir' in p) { fora.push(p.substituir); todas.push(p.por); }
    else if ('adicionar' in p) todas.push(p.adicionar);
  }
  return { id: caso.id, condicao: caso.condicao, respostas };
});
process.stdout.write(JSON.stringify(saida));
