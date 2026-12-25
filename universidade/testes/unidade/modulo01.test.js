// M01.U02 a M01.U08 (24/12/2026): as mesmas regras de M01.U01 valem para todas as unidades do módulo, sem navegador.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const RAIZ = path.join(__dirname, '..', '..');
const ler = rel => fs.readFileSync(path.join(RAIZ, rel), 'utf8');
const g = { console }; g.window = g;
const ctx = vm.createContext(g);
['conteudo/curriculo.js', 'conteudo/complementos.js', 'conteudo/materiais-decisoes.js', 'app/materiais.js', 'app/figuras.js', 'app/percurso.js'].forEach(f => vm.runInContext(ler(f), ctx));
fs.readdirSync(path.join(RAIZ, 'conteudo/percursos')).filter(f => /^M01\.U0[2-8]\.js$/.test(f)).sort().forEach(f => vm.runInContext(ler('conteudo/percursos/' + f), ctx));
const UP = g.UPPercurso, CAT = g.UP_COMPLEMENTOS.materiais;
const CODIGOS = g.UP_CURRICULO.modulos.flatMap(m => [m.codigo].concat(m.unidades.map(u => u.codigo)));
const LISTA = JSON.parse(JSON.stringify(g.UP_PERCURSOS));
const EXTRAS = p => p.passos.concat(p.aprofundamento, p.recuperacao);
const tam = (q, k) => q.opcoes.find(o => o[0] === k)[1].length;

// Quem não leu a aula não pode acertar pela posição, pelo tamanho nem por palavras fortes nas erradas.
function semPista(qs, nome) {
  const seq = qs.map(q => 'abc'.indexOf(q.certo));
  for (const k of [0, 1, 2]) assert.ok(seq.filter(x => x === k).length >= Math.floor(qs.length / 4), `${nome}: posição ${k} quase não usada`);
  for (let n = 1; n <= 4; n++) { let igual = 0; for (let i = n; i < seq.length; i++) { igual = seq[i] === seq[i - n] ? igual + 1 : 0; assert.ok(igual < Math.max(3, n + 1), `${nome}: respostas repetem de ${n} em ${n}`); } }
  const longa = qs.filter(q => q.opcoes.every(o => o[0] === q.certo || o[1].length < tam(q, q.certo))).map(q => q.id);
  const curta = qs.filter(q => q.opcoes.every(o => o[0] === q.certo || o[1].length > tam(q, q.certo))).map(q => q.id);
  assert.ok(longa.length <= qs.length * 0.5, `${nome}: a certa é a mais longa em ${longa}`);
  assert.ok(curta.length <= qs.length * 0.5, `${nome}: a certa é a mais curta em ${curta}`);
}

for (const p of LISTA) test(`${p.codigo}: formato, objetivos, escrita, frases curtas e perguntas sem pista`, () => {
  assert.deepEqual(JSON.parse(JSON.stringify(UP.validar(p, { codigos: CODIGOS, catalogo: CAT.map(m => m.id) }))), []);
  assert.equal(p.estado, 'piloto', 'só vira aprovado com o aceite do Flavio');
  const n = p.codigo.slice(-2);
  assert.ok(EXTRAS(p).every(s => s.id.startsWith(`u${n}-`)));
  assert.deepEqual(p.passos.map(s => s.tipo), ['registro', 'registro', 'classificar', 'fontes', 'laboratorio', 'registro', 'avaliacao']);
  assert.deepEqual(p.revisoesTarefas.map(r => r.dias), [1, 7, 30, 90]);
  assert.ok(p.revisoesTarefas[2].depois, 'a revisão de 30 dias pede a previsão antes do resultado');
  // Todo objetivo tem critério e aparece na aula, na síntese e na avaliação.
  assert.ok(p.objetivos.every(o => o.criterio && o.critico && o.aplicar));
  for (const o of p.objetivos) for (const i of [1, 5, 6]) assert.ok(p.passos[i].objetivos.includes(o.id), `${o.id} fora de ${p.passos[i].id}`);
  const itens = p.passos.flatMap(s => UP.itensDe(s)), escrita = p.passos.flatMap(s => UP.camposDe(s)).filter(c => !c.opcional).length;
  assert.ok(itens.some(it => it.palpite), 'tem palpite antes da explicação');
  assert.equal(UP.camposDe(p.passos[0]).length, 0, 'começa por toque');
  assert.ok(escrita >= 11 && escrita <= 15, 'respostas escritas obrigatórias: ' + escrita);
  assert.ok(p.passos[4].adiavel && p.passos[4].modelo && p.passos[4].semIA);
  const tres = itens.filter(it => it.certo && it.opcoes && it.opcoes.length > 2);
  assert.ok(tres.length >= 10, 'perguntas: ' + tres.length);
  semPista(tres, p.codigo);
  for (const it of EXTRAS(p).flatMap(s => UP.itensDe(s)).filter(x => x.certo && x.opcoes && x.opcoes.length > 2).concat(p.sondagem.um, p.sondagem.dois)) {
    const l = it.opcoes.map(o => o[1].length), certa = it.opcoes.find(o => o[0] === it.certo)[1];
    assert.ok(Math.max(...l) / Math.min(...l) <= 1.8, `${it.id}: tamanhos muito diferentes ${l}`);
    assert.ok(!it.opcoes.some(o => /\b(só|somente|sempre|nunca|nada)\b/i.test(o[1])), `${it.id}: palavra que entrega`);
    assert.doesNotMatch(it.exp, /^você (ficou|identificou|acertou)|alternativa [abc]\b/i);
    if (it.dica) assert.ok(!it.dica.includes(certa), 'a pista entrega: ' + it.id);
  }
  for (const it of tres) assert.ok(it.dica, 'sem pista: ' + it.id);
  // O exercício de classificar usa todas as categorias, sem alternância mecânica.
  const cl = p.passos[2], seis = cl.itens.filter(it => !it.depois);
  assert.ok(seis.length >= 6);
  for (const [k] of cl.opcoes) assert.ok(seis.filter(it => it.certo === k).length >= Math.floor(seis.length / cl.opcoes.length), `${k} pouco usada`);
  assert.ok(seis.some((it, i) => i > 1 && it.certo !== seis[i - cl.opcoes.length]?.certo), 'ordem sem padrão');
  for (const s of EXTRAS(p)) for (const t of (s.blocos || []).flatMap(b => b.texto.concat(b.textoDepois || []))) for (const f of t.split(/[.?!:]/)) assert.ok(f.trim().split(/\s+/).length <= 24, 'frase longa: ' + f);
  // Toda palavra em negrito na aula tem definição para tocar.
  const negrito = p.passos[1].blocos.flatMap(b => b.texto.concat(b.textoDepois || [])).flatMap(t => [...t.matchAll(/\*\*([^*]+)\*\*/g)].map(m => m[1].toLowerCase()));
  for (const k of negrito) if (!['que', 'como'].includes(k)) assert.ok(p.termos[k], `${p.codigo}: "${k}" sem definição`);
  // Os materiais desta versão são opcionais: a unidade inteira funciona sem internet.
  assert.ok(p.passos[3].materiais.length >= 2 && p.passos[3].materiais.every(m => m.opcional));
  assert.match(UP.resumoTexto(p, { registro: {}, unidade: {}, mat: {}, catalogo: CAT, titulo: 'X', hoje: '2000-01-05' }), /O que conta como D3/);
});
