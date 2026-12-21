// Uso: node gerar-base.cjs. Lê o conteúdo do App (sem alterar) e grava base.js. Rode de novo quando as aulas mudarem.
'use strict';
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const raiz = path.join(__dirname, '../../quantum/universidade/conteudo');
const janela = { console }; janela.window = janela; vm.createContext(janela);
const unidades = fs.readdirSync(path.join(raiz, 'unidades')).filter(n => /^M\d\d\.U\d\d\.js$/.test(n)).sort();
for (const n of ['unidades/_registro.js', ...unidades.map(n => 'unidades/' + n), 'curriculo.js', 'complementos.js', 'caderno.js'])
  vm.runInContext(fs.readFileSync(path.join(raiz, n), 'utf8'), janela, { filename: n });
const base = [], vivo = x => x && !x.obsoleto;
const por = (origem, tipo, u, t, x, q) => { if (x) base.push({ id: base.length, origem, tipo, u, t: t || '', x, ...(q ? { q } : {}) }); };
for (const u of janela.UP_UNIDADES_LISTA.filter(vivo)) for (const e of u.etapas.filter(vivo)) {
  por('aula', 'ideia', u.codigo, e.titulo, e.ideia);
  for (const p of e.pontos.filter(vivo)) por('aula', 'ponto', u.codigo, '', typeof p === 'string' ? p : p.texto);
  for (const g of e.glossario.filter(vivo)) por('aula', 'glossario', u.codigo, g.t, g.d);
  for (const p of e.perguntas.filter(vivo)) por('aula', 'pergunta', u.codigo, '', p.a, p.q);
  for (const p of e.praticas.filter(vivo)) por('aula', 'exemplo', u.codigo, '', `${p.ops[p.c].replace(/\.$/, '')}. ${p.exp}`, p.q);
}
const c = janela.UP_CADERNO;
const mapa = (u, m) => { const nome = Object.fromEntries(m.nos.map(n => [n.id, n.t])); for (const [a, b, r] of m.arestas) por('caderno', 'relacao', u, '', `“${nome[a]}” ${r} “${nome[b]}”.`); };
for (const [k, m] of Object.entries(c.modulos)) { for (const x of [...m.sintese, ...m.questoes, ...m.atencao]) por('caderno', 'sintese', k, '', x); mapa(k, m.mapa); }
for (const [k, u] of Object.entries(c.unidades)) {
  for (const x of u.essencial) por('caderno', 'ponto', k, '', x);
  for (const [t, d] of u.conceitos) por('caderno', 'glossario', k, t, d);
  for (const x of u.atencao) por('caderno', 'ponto', k, '', x);
  for (const [v, x] of u.ligacoes) por('caderno', 'ligacao', k, v, x);
  mapa(k, u.mapa);
}
for (const a of c.autores) por('caderno', 'autor', a.un.join(', '), a.nome, `${a.nome}${a.datas ? ` (${a.datas})` : ''}. ${a.ideia}` + (a.obras.length ? ` Obras: ${a.obras.join('; ')}.` : ''));
const titulos = Object.fromEntries((janela.UP_COMPLEMENTOS.materiais || []).map(m => [m.id, m.titulo]));
for (const [id, x] of Object.entries(c.resumos)) por('caderno', 'resumo', '', titulos[id], x);
const dadas = new Set(janela.UP_UNIDADES_LISTA.map(u => u.codigo));
for (const m of janela.UP_CURRICULO.modulos) for (const u of m.unidades) por('curriculo', dadas.has(u.codigo) ? 'dada' : 'futura', u.codigo, u.titulo, u.temas);
fs.writeFileSync(path.join(__dirname, 'base.js'), '// Gerado por gerar-base.cjs a partir do conteúdo do App. Não editar à mão.\nglobalThis.UP_BASE_AULAS = [\n' + base.map(b => JSON.stringify(b)).join(',\n') + '\n];\n');
const conta = {}; for (const b of base) conta[b.origem] = (conta[b.origem] || 0) + 1;
console.log('trechos:', base.length, conta, 'unidades:', [...dadas].join(' '));
