// Uso: node avaliar.cjs casos.json. Acerto dentro das aulas: algum texto de "certo" no principal ou nos complementos.
// Fora das aulas: acerto se não apresentar trecho estudado como resposta. Referência: busca atual do App (responderLocal), mesma regra.
'use strict';
const fs = require('node:fs');
for (const n of ['fetch', 'XMLHttpRequest', 'WebSocket', 'localStorage', 'indexedDB']) Object.defineProperty(globalThis, n, { configurable: true, get() { throw new Error('proibido: ' + n); } });
require('./base.js');
const { preparar, consultar } = require('./consulta.js'), base = globalThis.UP_BASE_AULAS, idx = preparar(base);
const app = fs.readFileSync(require('node:path').join(__dirname, '../../quantum/universidade/app/consulta.js'), 'utf8');
const fonteTermos = /^ *const termos = .*$/m.exec(app) || /function termos\([\s\S]*?\n  \}/.exec(app);
const auxiliares = (app.match(/^  const (?:normalizar|limpar|semAcento|vazias|VAZIAS|comuns)\b.*$/gm) || []).join('\n');
const termosApp = new Function(auxiliares + '\n' + fonteTermos[0] + '\nreturn termos;')();
function buscaAtual(q) {
  const b = [...termosApp(q)]; let melhor = 0, t = null;
  for (const x of base.filter(b => b.origem === 'aula' && ['ponto', 'ideia'].includes(b.tipo))) { const p = termosApp(x.x), n = b.filter(k => p.has(k)).length; if (n > melhor) { melhor = n; t = x.x; } }
  return t;
}
let nova = [0, 0], atual = [0, 0], inventado = 0;
const textos = new Set(base.map(b => b.x));
for (const c of JSON.parse(fs.readFileSync(process.argv[2], 'utf8'))) {
  const r = consultar(idx, c.q), t = [r.principal, ...r.mais].filter(Boolean).map(b => b.t + ' ' + b.x), a = buscaAtual(c.q), i = c.fora ? 1 : 0;
  inventado += [r.principal, ...r.mais, ...r.ligacoes].filter(b => b && !textos.has(b.x)).length;
  const ok = c.fora ? !t.length : c.certo.some(k => t.some(x => x.includes(k))), okA = c.fora ? !a : !!a && c.certo.some(k => a.includes(k));
  nova[i] += ok; atual[i] += okA;
  if (!ok) console.log('errou:', c.q, '=>', r.tipo, r.perto ? 'perto: ' + r.perto.t : '', t.map(x => x.slice(0, 90)));
}
console.log(`nova: aulas ${nova[0]}/20, fora ${nova[1]}/10 | busca atual do App: aulas ${atual[0]}/20, fora ${atual[1]}/10 | textos fora da base: ${inventado}`);
