// Etapa 03 (19/12/2026): Biblioteca organizada pelas decisões aprovadas e percursos da trilha, sem navegador.
// Confere os 46 IDs, as contagens antes e depois por área (incluindo o Arquivo) e a validação dos dados.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const RAIZ = path.join(__dirname, '..', '..');
const ler = rel => fs.readFileSync(path.join(RAIZ, rel), 'utf8');
function carregar(extras = []) {
  const g = { console }; g.window = g;
  const ctx = vm.createContext(g);
  ['conteudo/curriculo.js', 'conteudo/complementos.js', 'conteudo/materiais-decisoes.js', 'app/materiais.js', 'app/figuras.js', 'app/percurso.js', ...extras].forEach(f => vm.runInContext(ler(f), ctx, { filename: f }));
  fs.readdirSync(path.join(RAIZ, 'conteudo/percursos')).filter(f => /^M\d\d\.U\d\d\.js$/.test(f)).forEach(f => vm.runInContext(ler('conteudo/percursos/' + f), ctx));
  return g;
}
// O piloto v2 ficou como material de teste (testes/versoes): exercita todos os tipos de etapa. O v3 é o conteúdo do app.
const P2 = (() => { const g = {}; g.window = g; vm.runInContext(ler('testes/versoes/M01.U01.v2.js'), vm.createContext(g)); return JSON.parse(JSON.stringify(g.UP_PERCURSOS[0])); })();
const puro = v => JSON.parse(JSON.stringify(v));
const G = carregar();
const CAT = G.UP_COMPLEMENTOS.materiais, BIB = G.UP_BIBLIOTECA, UB = G.UPBiblioteca, UP = G.UPPercurso;
const CODIGOS = G.UP_CURRICULO.modulos.flatMap(m => [m.codigo].concat(m.unidades.map(u => u.codigo)));

// Piloto v2 de M01.U01: 5 materiais novos, aprovados pelo Flavio em 22/12/2026 (cat. B). Os 46 IDs aprovados em 19/12
// continuam com a mesma decisão.
const NOVOS_V2 = ['pc-simons-atencao', 'pc-bach-mascara', 'pc-bach-adelson', 'pc-macedo-refracao', 'pc-rossini-atencao'];
// Da busca do Flavio no Gemini, conferidos em 23/12/2026 (textos fáceis em português, opcionais).
const NOVOS_V3 = ['pc-invivo-ilusoes', 'pc-ufmg-lua'];
test('46 IDs aprovados em 19/12 + 5 aprovados em 22/12 + 2 de 23/12: todos com decisão, nenhum ID removido ou repetido', () => {
  const ids = CAT.map(m => m.id);
  assert.equal(ids.length, 53);
  assert.equal(new Set(ids).size, 53);
  assert.deepEqual(puro(ids.slice(-7)), NOVOS_V2.concat(NOVOS_V3), 'os novos entram no fim do catálogo, sem mexer nos antigos');
  // Aprovados pelo Flavio em 22/12/2026. O vídeo de Simons continua com a reconferência pendente: ninguém o assistiu.
  NOVOS_V2.forEach(id => { assert.equal(BIB.itens[id].cat, 'B', id); assert.match(BIB.itens[id].nota, /pelo Flavio em 22\/12\/2026/, id); });
  assert.equal(BIB.itens['pc-simons-atencao'].reconferencia.estado, 'pendente');
  assert.deepEqual(puro(Object.keys(BIB.itens).sort()), puro(ids.slice().sort()));
  assert.deepEqual(puro(UB.validar(CAT, BIB, CODIGOS)), []);
});

test('categorias do parecer aprovado: A 15, B 13 (+5 em 22/12, +2 em 23/12), C 13, D 3, E 2, F 0', () => {
  const c = puro(UB.contagens(CAT, BIB).categorias);
  assert.deepEqual(c, { A: 15, B: 20, C: 13, D: 3, E: 2, F: 0 });
});

test('contagens antes e depois por área: nada some; só a resenha de Hume vai para o Arquivo', () => {
  const r = puro(UB.contagens(CAT, BIB));
  // +5 da v2: 2 artigos (Biblioteca), 1 vídeo (Aulas), 2 atividades (Exercícios)
  assert.deepEqual(r.antes, { Biblioteca: 34, Aulas: 13, 'Exercícios': 6, Arquivo: 0, total: 53 });
  assert.deepEqual(r.depois, { Biblioteca: 33, Aulas: 13, 'Exercícios': 6, Arquivo: 1, total: 53 });
  // Ajuste de 19/12: só M01.U01 é unidade ativa; M01.U02 e M01.U03 ficam em Próximas, com vínculos preservados.
  assert.deepEqual(r.proximas, { Biblioteca: 24, Aulas: 11, 'Exercícios': 3 });
  // Com as três unidades antigas ativas, as Próximas seriam as de antes (a regra de organização não mudou)
  assert.deepEqual(puro(UB.contagens(CAT, BIB, ['M01.U01', 'M01.U02', 'M01.U03']).proximas), { Biblioteca: 7, Aulas: 3, 'Exercícios': 1 });
  console.log('Contagens (relatório):', JSON.stringify(r));
});

test('Arquivo reversível: pc-kriterion-hume arquivado com nota do caderno; pc-v-univesp-intro só depois de conferir', () => {
  const k = UB.enriquecer(CAT.find(m => m.id === 'pc-kriterion-hume'), BIB, {});
  assert.equal(k.estado, 'arquivado'); assert.match(k.notaCaderno, /inferência causal/);
  assert.equal(UB.enriquecer(CAT.find(m => m.id === 'pc-kriterion-hume'), BIB, { 'pc-kriterion-hume': true }).estado, 'ativo', 'restaurar devolve à lista');
  const u = UB.enriquecer(CAT.find(m => m.id === 'pc-v-univesp-intro'), BIB, {});
  assert.equal(u.cat, 'E'); assert.equal(u.estado, 'ativo'); assert.match(u.pendencias.join(' '), /sobreposição/);
});

test('vínculos múltiplos não duplicam a obra; destinos futuros vão para Próximas', () => {
  const lista = CAT.map(m => UB.enriquecer(m, BIB, {}));
  const o = UB.organizar(lista, { atuais: UB.unidadesAtivas(BIB, '') });
  const ids = [...o.agora, ...o.proximas, ...o.arquivo].map(m => m.id);
  assert.equal(ids.length, 53); assert.equal(new Set(ids).size, 53);
  assert.ok(o.proximas.some(m => m.id === 'pc-seeing-theory'));
  assert.ok(o.agora.some(m => m.id === 'm-ime-metodo'), 'M01.U01 secundário mantém o método na lista atual');
  const u01 = UB.organizar(lista, { unidade: 'M01.U01', atuais: UB.unidadesAtivas(BIB, '') }).agora.map(m => m.id);
  assert.deepEqual(puro(u01.slice(0, 3).sort()), ['pc-ilusoes', 'pc-muller-lyer', 'pc-v-sensacao']);
  assert.ok(!u01.includes('pc-andrade'), 'vínculo com U01 não confirmado sai de U01');
});

test('correções da seção 6 aparecem e o original fica guardado; datas ambíguas continuam pendentes', () => {
  const t = UB.enriquecer(CAT.find(m => m.id === 'm-usp-teeteto'), BIB, {});
  assert.match(t.autor, /Luciano Ferreira de Souza/); assert.equal(t.original.autor, 'Tese de doutorado, FFLCH-USP');
  assert.match(UB.enriquecer(CAT.find(m => m.id === 'm-pucrio-gettier'), BIB, {}).autor, /Rogério Soares da Costa/);
  assert.match(UB.enriquecer(CAT.find(m => m.id === 'm-unesp-falsif'), BIB, {}).autor, /Tassinari/);
  assert.match(UB.enriquecer(CAT.find(m => m.id === 'pc-nunes-hume'), BIB, {}).porque, /45 min/);
  const e = UB.enriquecer(CAT.find(m => m.id === 'm-unesp-ebook'), BIB, {});
  assert.match(e.ano, /a confirmar/); assert.ok(e.pendencias.length >= 1);
  const r = UB.enriquecer(CAT.find(m => m.id === 'pc-f-rashomon'), BIB, {});
  assert.match(r.porque, /87 min/); assert.doesNotMatch(r.porque, /Grátis/); assert.match(r.aviso, /Legendas em português não confirmadas/);
  assert.match(UB.enriquecer(CAT.find(m => m.id === 'pc-seeing-theory'), BIB, {}).idioma, /sem português/);
});

test('Gettier: uma só tradução essencial; Wason: enunciado separado e solução fora do texto visível', () => {
  const g = ['m-gettier-pt', 'pc-gettier-teixeira'].map(id => UB.enriquecer(CAT.find(m => m.id === id), BIB, {}));
  assert.deepEqual(g.map(m => m.cat), ['A', 'B']);
  assert.match(g[1].nota, /Leia só uma/);
  const w = UB.enriquecer(CAT.find(m => m.id === 'pc-wason'), BIB, {});
  assert.ok(w.enunciado && w.solucao);
  assert.doesNotMatch(w.enunciado, /modus|erro clássico/); assert.doesNotMatch(w.porque, /modus|erro clássico/);
});

test('percurso M01.U01 válido; dados incompletos são recusados', () => {
  const opc = { codigos: CODIGOS, catalogo: CAT.map(m => m.id) };
  const p = P2;
  assert.deepEqual(puro(UP.validar(p, opc)), []);
  for (const s of p.passos) for (const k of ['id', 'objetivo', 'duracao', 'instrucao', 'recurso', 'ferramenta', 'evidencia']) assert.ok(s[k], `${s.id} tem ${k}`);
  const ruim = JSON.parse(JSON.stringify(p));
  delete ruim.passos[0].evidencia; ruim.passos[1].id = ruim.passos[0].id; ruim.passos[3].materiais[0].ref = 'nao-existe'; ruim.passos[2].objetivos = ['o9'];
  ruim.passos[1].blocos[1].campos[0].id = ruim.passos[1].blocos[0].campos[0].id; ruim.passos[6].pistas = ['dica'];
  const e = UP.validar(ruim, opc).join('\n');
  assert.match(e, /falta evidencia/); assert.match(e, /etapa repetida/); assert.match(e, /ref inexistente/); assert.match(e, /objetivo inexistente o9/);
  assert.match(e, /campo repetido a-recupere/); assert.match(e, /a avaliação não tem pistas/);
});

// Alternativas que não entregam a resposta: posição sem padrão, tamanhos parecidos e a certa nem sempre a mais longa.
function semPista(qs, nome) {
  const seq = qs.map(q => 'abc'.indexOf(q.certo)), tam = (q, k) => q.opcoes.find(o => o[0] === k)[1].length;
  for (const k of [0, 1, 2]) assert.ok(seq.filter(x => x === k).length >= Math.floor(qs.length / 4), `${nome}: posição ${k} quase não usada`);
  for (let n = 1; n <= 4; n++) { let igual = 0; for (let i = n; i < seq.length; i++) { igual = seq[i] === seq[i - n] ? igual + 1 : 0; assert.ok(igual < Math.max(3, n + 1), `${nome}: respostas repetem de ${n} em ${n}`); } }
  const longa = qs.filter(q => q.opcoes.every(o => o[0] === q.certo || o[1].length < tam(q, q.certo))).length;
  assert.ok(longa <= qs.length * 0.5, `${nome}: a certa é a mais longa em ${longa} de ${qs.length}`);
  for (const q of qs) { const l = q.opcoes.map(o => o[1].length); assert.ok(Math.max(...l) / Math.min(...l) <= 1.8, `${nome} ${q.id}: tamanhos muito diferentes ${l}`); }
}

test('piloto v3.1: palpite antes da explicação, escrita que cresce, relatos sem padrão, frases curtas e referências válidas', () => {
  const p = G.UP_PERCURSOS.find(x => x.codigo === 'M01.U01'), opc = { codigos: CODIGOS, catalogo: CAT.map(m => m.id) };
  assert.deepEqual(puro(UP.validar(p, opc)), []);
  assert.equal(p.versao, 5); assert.equal(p.rotulo, 'v3.2'); assert.equal(p.estado, 'piloto'); assert.equal(p.passos.length, 7);
  assert.ok(!p.passos.some(s => /diagn/i.test(s.id + s.titulo)), 'o diagnóstico é do módulo');
  const passo = id => p.passos.find(s => s.id === id), escrita = id => UP.camposDe(passo(id)).filter(c => !c.opcional).length;
  assert.doesNotMatch(JSON.stringify(passo('u01-comeco')), /refra|caminho da luz/i, 'o palpite vem antes da explicação');
  assert.ok(UP.itensDe(passo('u01-comeco')).some(it => it.palpite));
  assert.deepEqual(['u01-comeco', 'u01-relato-causa', 'u01-aula', 'u01-fontes', 'u01-sintese'].map(escrita), [0, 1, 2, 2, 4], 'a escrita cresce');
  // v3.2: todo objetivo é cobrado por escrito e a unidade não passa de 15 respostas obrigatórias.
  assert.match(passo('u01-sintese').campos.map(c => c.rotulo).join(' '), /atenção e a experiência anterior/);
  assert.ok(p.passos.reduce((n, s) => n + escrita(s.id), 0) <= 15);
  assert.ok(UP.camposDe(passo('u01-aula'))[0].inicio, 'a primeira escrita é completar uma frase');
  // Os seis relatos: metade de cada, sem alternância, sem "porque" que entregue e com uma previsão.
  const seis = passo('u01-relato-causa').itens.filter(it => !it.depois), seq = seis.map(it => it.certo[0]).join('');
  assert.equal(seis.length, 6); assert.equal(seis.filter(it => it.certo === 'registro').length, 3);
  assert.doesNotMatch(seq, /^(ri)+$|^(ir)+$/); assert.ok(!seis.some(it => /porque/i.test(it.texto)));
  semPista(p.passos.flatMap(s => UP.itensDe(s)).filter(it => it.opcoes && it.certo), 'M01.U01');
  for (const s of p.passos) for (const t of (s.blocos || []).flatMap(b => b.texto.concat(b.textoDepois || []))) for (const f of t.split(/[.?!:]/)) assert.ok(f.trim().split(/\s+/).length <= 24, 'frase longa: ' + f);
  // Toda pergunta com segunda tentativa tem pista própria, que não entrega a resposta; a explicação serve a quem errou.
  for (const it of p.passos.flatMap(s => UP.itensDe(s)).filter(x => x.certo && x.opcoes && x.opcoes.length > 2)) {
    assert.ok(it.dica, 'sem pista: ' + it.id); assert.ok(!it.dica.includes(it.opcoes.find(o => o[0] === it.certo)[1]), 'a pista entrega: ' + it.id);
    assert.doesNotMatch(it.exp, /^você (ficou|identificou|acertou)/i);
  }
  // 24/12/2026: cada objetivo diz o que conta como D3, o erro crítico e como perguntar; isso vai no resumo.
  assert.ok(p.objetivos.every(o => o.criterio && o.critico && o.aplicar));
  const rs = UP.resumoTexto(p, { registro: {}, unidade: {}, mat: {}, catalogo: CAT, titulo: 'X', hoje: '2000-01-05' });
  assert.match(rs, /O que conta como D3 em cada objetivo \(proposta em teste/); assert.equal((rs.match(/Erro crítico:/g) || []).length, 3); assert.match(rs, /Só mostre o resultado depois/);
  assert.doesNotMatch(UP.resumoTexto(P2, { registro: {}, unidade: {}, mat: {}, catalogo: CAT, titulo: 'X', hoje: '2000-01-05' }), /Erro crítico:/, 'percurso sem critério continua como antes');
  // 24/12/2026: exemplo e contraexemplo nas quatro ideias da aula, e o extra com pares em que só um detalhe muda.
  assert.deepEqual(puro(passo('u01-aula').blocos.filter(b => b.contraste).map(b => b.id)), ['a', 'b', 'c', 'd']);
  const extra = p.aprofundamento.find(s => s.id === 'u01-ap-causas'), it = k => UP.itensDe(extra).find(x => x.id === k);
  assert.deepEqual(puro(it('i1').opcoes), puro(it('i2').opcoes)); assert.notEqual(it('i1').certo, it('i2').certo);
  assert.deepEqual(puro(it('i3').opcoes), puro(it('i4').opcoes)); assert.notEqual(it('i3').certo, it('i4').certo);
  const semPorque = JSON.parse(JSON.stringify(p)); delete semPorque.passos[1].blocos[0].contraste.porque; assert.match(UP.validar(semPorque, opc).join(), /contraste precisa/);
  // Toda palavra com definição na aula está no glossário do app.
  for (const k of ['estímulo', 'sensação', 'percepção', 'inferência', 'observação', 'atenção', 'hipótese', 'refração']) assert.ok(p.termos[k], k);
  const ruim = JSON.parse(JSON.stringify(p)); ruim.passos[0].blocos[0].itens[0].certo = 'z'; ruim.passos[1].blocos[1].itens[0].id = 'i1';
  ruim.passos[5].relembrar[0].de = 'u01-comeco:nao-existe'; ruim.passos[1].adiavel = true; ruim.passos[0].blocos[0].figura = 'nao-existe'; delete ruim.sondagem.um; ruim.passos[0].blocos[1].itens[0].dica = 'x';
  const e = UP.validar(ruim, opc).join('\n'); assert.match(e, /pergunta de toque precisa/); assert.match(e, /pergunta de toque repetida/);
  assert.match(e, /relembrar aponta para/); assert.match(e, /adiavel só vale/); assert.match(e, /figura inexistente/); assert.match(e, /sondagem precisa/); assert.match(e, /palpite não tem dica/);
});

test('v3.1: prática pendente libera a etapa seguinte, não conta como feita e volta no fim', () => {
  const p = G.UP_PERCURSOS.find(x => x.codigo === 'M01.U01'), f = { feito: '2000-01-01' }, ids = p.passos.map(s => s.id);
  const r = { passos: Object.fromEntries(ids.slice(0, 4).map(i => [i, f])) }; r.passos['u01-laboratorio'] = { adiado: '2000-01-02' };
  assert.equal(UP.proximoPasso(p, r).id, 'u01-sintese'); assert.equal(UP.posicao(p, r).concluidas, 4);
  assert.equal(UP.bloqueio(p, r, p.passos[4]), '', 'a pendente continua aberta'); assert.notEqual(UP.bloqueio(p, r, p.passos[6]), '');
  assert.deepEqual(puro(UP.praticasPendentes(p, r)).map(s => s.id), ['u01-laboratorio']);
  r.passos['u01-sintese'] = r.passos['u01-avaliacao'] = f;
  assert.equal(UP.proximoPasso(p, r).id, 'u01-laboratorio');
});

test('v3.1: as contas das figuras (refração e meio da linha)', () => {
  const F = G.UPFiguras;
  assert.equal(F.refratar(0), 0, 'na perpendicular não há desvio'); assert.ok(Math.abs(F.refratar(30) - 41.7) < 0.1); assert.equal(F.refratar(60), null, 'reflexão interna total');
  assert.equal(F.desvio(160), 0); assert.equal(F.desvio(174), 5); assert.equal(F.desvio(146), -5);
  assert.equal(F.LETRAS.split(' ').filter(x => x === 'A').length, 5); assert.equal(F.LETRAS.split(' ')[F.LETRAS.split(' ').indexOf('I') + 1], 'O');
});

test('diagnóstico do módulo v3: 2 por unidade, resposta entre as opções, sem padrão nem alternativa que entregue', () => {
  const g = carregar(['app/diagnostico.js', 'conteudo/diagnosticos/M01.js']), D = g.UPDiagnostico, d = g.UP_DIAGNOSTICOS[0];
  assert.deepEqual(puro(D.validar(d, { codigos: CODIGOS })), []);
  assert.equal(d.versao, 3);
  const us = G.UP_CURRICULO.modulos.find(m => m.codigo === 'M01').unidades.map(u => u.codigo);
  for (const u of us) assert.equal(d.perguntas.filter(q => q.unidade === u).length, 2, u);
  semPista(d.perguntas, 'diagnóstico');
  for (const q of d.perguntas) assert.ok(!q.opcoes.some(o => /\b(só|sempre|nunca|nada serve)\b/i.test(o[1])), q.id + ': palavra que entrega a errada');
  const ruim = JSON.parse(JSON.stringify(d)); ruim.perguntas[0].certo = 'z'; ruim.perguntas[1].id = 'q01'; ruim.perguntas[2].unidade = 'M02.U01';
  const e = D.validar(ruim, { codigos: CODIGOS }).join('\n');
  assert.match(e, /resposta fora/); assert.match(e, /repetido/); assert.match(e, /fora do módulo/);
});

test('modelo de percurso (MODELO.js.txt) é um percurso válido', () => {
  const txt = ler('conteudo/percursos/MODELO.js.txt');
  const j = JSON.parse(txt.slice(txt.indexOf('/* PERCURSO-INICIO */') + 21, txt.indexOf('/* PERCURSO-FIM */')));
  assert.deepEqual(puro(UP.validar(j, { codigos: CODIGOS, catalogo: CAT.map(m => m.id) })), []);
});

test('material pendente não pode ser concluído; material do catálogo herda a ficha sem duplicar', () => {
  const p = P2, f = p.passos.find(s => s.tipo === 'fontes');
  const lista = CAT.map(m => UB.enriquecer(m, BIB, {}));
  const ms = f.materiais.map(x => UP.materialDe(x, lista));
  // v2: as três lacunas da v1 foram preenchidas (atenção, conhecimento prévio, inferência) por materiais opcionais
  // em revisão; nenhum espaço reservado sobrou. O espaço reservado continua bloqueado:
  assert.equal(ms.filter(m => m.pendente).length, 0);
  assert.deepEqual(puro(UP.faltasMaterial(UP.materialDe({ pendente: true, funcao: 'x' }, lista))), ['aguardando fonte verificada da curadoria']);
  assert.deepEqual(puro(ms.filter(m => m.opcional).map(m => m.ref)), ['pc-simons-atencao', 'pc-bach-mascara', 'pc-bach-adelson']);
  assert.ok(!ms.some(m => m.ref === 'pc-v-sensacao'), 'vídeo sem reconferência saiu do percurso v2 (continua na Biblioteca)');
  const il = ms.find(m => m.ref === 'pc-ilusoes');
  assert.equal(il.autoria, CAT.find(m => m.id === 'pc-ilusoes').autor); assert.deepEqual(puro(UP.faltasMaterial(il)), []);
});

test('resumo para avaliação: original, correção, ajuda e dúvida; nada de chaves; domínio não é inferido', () => {
  const p = P2;
  const reg = { passos: { 'u01-diagnostico': { feito: '2000-01-02' } }, respostas: {
      'u01-diagnostico:vejo': { original: { texto: 'FICTICIO-ORIGINAL', em: '2000-01-02T10:00:00.000Z' }, correcoes: [{ texto: 'FICTICIO-CORRECAO', em: '2000-01-02T11:00:00.000Z' }] },
      'u01-sintese:duvida': { original: { texto: 'FICTICIO-DUVIDA', em: '2000-01-02T12:00:00.000Z' } } },
    escolhas: { 'u01-relato-causa:g1': { primeira: 'interpretacao' }, 'u01-relato-causa:g2': { primeira: 'interpretacao' } },
    ajudas: [{ id: 'aj-1', passo: 'u01-diagnostico', origem: 'Q (IA)', texto: 'FICTICIO-AJUDA', em: '2000-01-02T10:30:00.000Z' }], devolutivas: [], transferencia: [] };
  const t = UP.resumoTexto(p, { registro: reg, unidade: {}, mat: { 'pc-ilusoes': { status: 'Concluído', notas: 'FICTICIO-NOTA-PRIVADA' } }, catalogo: CAT, titulo: 'X', hoje: '2000-01-03' });
  for (const x of ['FICTICIO-ORIGINAL', 'FICTICIO-CORRECAO', 'FICTICIO-AJUDA', 'FICTICIO-DUVIDA', 'Pronto, estudei.', 'NA (não avaliado)', '1 de 6 certas', 'ESTUDADO (Concluído): Ilusões',
    'PILOTO v2', 'Evidências por objetivo', 'Não contam como registro acadêmico oficial', 'Errei: "1. Da esquerda'])
    assert.ok(t.includes(x), 'falta no resumo: ' + x);
  assert.ok(!t.includes('FICTICIO-NOTA-PRIVADA'), 'anotações livres da Biblioteca não vão no resumo');
  assert.doesNotMatch(t, /\bXP\b|chave|token|\bponte\b|senha/i);
  assert.match(t, /Errei: "1\. Da esquerda[^\n]*" — marquei: \S/, 'mostra a alternativa marcada');
  reg.revisoes = [{ data: '2000-01-03', resultado: 'retida', nota: '', etapa: 0, tarefa: 'FICTICIO-TAREFA', resposta: 'FICTICIO-RESP-REV' }, { data: '2000-01-04', resultado: 'falha', nota: 'FICTICIO-SEM-RESPOSTA', etapa: 1 }];
  const tr = UP.resumoTexto(p, { registro: reg, unidade: {}, mat: {}, catalogo: CAT, titulo: 'X', hoje: '2000-01-05' });
  assert.match(tr, /retida \(marcado pelo estudante\)\n  Tarefa: FICTICIO-TAREFA\n  Resposta sem consulta: FICTICIO-RESP-REV/); assert.match(tr, /FICTICIO-SEM-RESPOSTA/, 'revisão antiga, sem resposta, continua valendo');
  assert.equal(UP.errosClassificar(p, reg, 'u01-relato-causa'), 1);
  assert.equal(UP.proximoPasso(p, reg).id, 'u01-aula');
});

test('intervalos de revisão ajustáveis: 4 números crescentes de 1 a 365', () => {
  assert.equal(UP.intervalosValidos([1, 7, 30, 90]), true);
  assert.equal(UP.intervalosValidos([2, 10, 40, 120]), true);
  for (const r of [[1, 7, 30], [7, 1, 30, 90], [0, 7, 30, 90], [1, 7, 30, 400], [1, 7.5, 30, 90]]) assert.equal(UP.intervalosValidos(r), false, JSON.stringify(r));
});

test('unidade ativa: começa em M01.U01 e acompanha a trilha; valor inválido volta para a inicial', () => {
  assert.deepEqual(puro(UB.unidadesAtivas(BIB, '')), ['M01.U01']);
  assert.deepEqual(puro(UB.unidadesAtivas(BIB, 'M01.U02')), ['M01.U02']);
  assert.deepEqual(puro(UB.unidadesAtivas(BIB, 'x')), ['M01.U01']);
  const lista = CAT.map(m => UB.enriquecer(m, BIB, {}));
  const em02 = UB.organizar(lista, { atuais: ['M01.U02'] });
  assert.ok(em02.agora.some(m => m.id === 'm-gettier-pt')); assert.ok(em02.proximas.some(m => m.id === 'pc-ilusoes'));
});

test('12 vídeos com estado de reconferência registrado (pendente, com motivo); vídeo sem estado é recusado', () => {
  const vids = CAT.filter(m => m.tipo === 'Vídeo');
  assert.equal(vids.length, 13, '12 aprovados + o vídeo de Simons (v2)');
  vids.forEach(m => { const e = UB.enriquecer(m, BIB, {}); assert.equal(e.reconferencia.estado, 'pendente', m.id); assert.match(e.reconferencia.motivo, m.id === 'pc-simons-atencao' ? /não foi assistido/ : /YouTube/); });
  const b2 = puro(BIB); delete b2.itens['pc-v-popper'].reconferencia;
  assert.ok(UB.validar(CAT, b2, CODIGOS).some(e => /pc-v-popper: vídeo sem estado de reconferência/.test(e)));
  b2.itens['pc-v-popper'].reconferencia = { estado: 'feita', motivo: 'conferido' };
  assert.ok(UB.validar(CAT, b2, CODIGOS).some(e => /precisa da data/.test(e)));
});

test('Gettier: as duas traduções ficam (IDs preservados), uma só leitura exigida', () => {
  const lista = CAT.map(m => UB.enriquecer(m, BIB, {}));
  assert.deepEqual(puro(UB.gruposLeitura(lista)), { 'gettier-1963': ['m-gettier-pt', 'pc-gettier-teixeira'] });
  const pt = lista.find(m => m.id === 'm-gettier-pt'), tx = lista.find(m => m.id === 'pc-gettier-teixeira');
  assert.equal(pt.cat, 'A'); assert.equal(tx.cat, 'B'); assert.equal(tx.estado, 'ativo');
  assert.equal(UB.outroConcluido(tx, lista, { 'm-gettier-pt': { status: 'Concluído' } }), true);
  assert.equal(UB.outroConcluido(tx, lista, {}), false);
});

test('registros: piloto em percursoPiloto["código@vN"], oficial em percurso[código]; leitura não cria nada', () => {
  const base = { codigo: 'M01.U01', versao: 1, estado: 'piloto' };
  assert.deepEqual(puro(UP.ondeFica(base)), { grupo: 'percursoPiloto', chave: 'M01.U01@v1' });
  assert.deepEqual(puro(UP.ondeFica(Object.assign({}, base, { estado: 'aprovado' }))), { grupo: 'percurso', chave: 'M01.U01' });
  const S = { percursoPiloto: { 'M01.U01@v1': { respostas: { 'a:b': { original: { texto: 'x' } } }, aval: { o1: [{ nivel: 'D3' }] }, passos: { a: { feito: '2000-01-01' } } } } };
  const oficial = UP.leRegistro(S, Object.assign({}, base, { estado: 'aprovado' }));
  assert.deepEqual(puro(oficial.respostas), {}); assert.deepEqual(puro(oficial.aval), {}); assert.equal(oficial.conclusao, null);
  assert.equal(S.percurso, undefined, 'ler não grava');
  const ant = puro(UP.registrosPiloto(S, Object.assign({}, base, { estado: 'aprovado' })));
  assert.equal(ant.length, 1); assert.equal(ant[0].respostas, 1); assert.equal(ant[0].avaliacoes, 1);
  assert.equal(UP.registrosPiloto(S, base).length, 0, 'o próprio piloto não aparece como guardado');
});

test('posição ≠ concluídas e estados das etapas (concluída, disponível, pendente)', () => {
  const p = P2;
  const r = { passos: { [p.passos[0].id]: { feito: '2000-01-01' }, [p.passos[2].id]: { feito: '2000-01-01' } } };
  assert.deepEqual(puro(UP.posicao(p, r)), { etapa: 2, total: 7, concluidas: 2 });
  const e = puro(UP.estadosEtapas(p, r)).map(x => x.estado);
  assert.deepEqual(e, ['concluida', 'disponivel', 'concluida', 'pendente', 'pendente', 'pendente', 'pendente']);
});

test('piloto v2: **negrito** é a única marcação; HTML do texto é escapado (sem XSS)', () => {
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  assert.equal(UP.marcar(esc, 'a **b** c'), 'a <b>b</b> c');
  const x = UP.marcar(esc, '**<img src=x onerror=alert(1)>** <script>');
  assert.doesNotMatch(x, /<img|<script/); assert.match(x, /<b>&lt;img/);
});

test('piloto v2: backup recusa rascunhos, blocos ou pistas em formato errado', () => {
  const g = { console }; g.window = g;
  const c = vm.createContext(g);
  vm.runInContext(ler('app/backup.js'), c);
  const ok = { esquema: 2, percursoPiloto: { 'M01.U01@v2': { passos: {}, respostas: {}, aval: {}, ajudas: [], devolutivas: [], transferencia: [], revisoes: [], rascunhos: {}, blocos: { 'u01-aula': 2 }, pistas: {} } } };
  assert.deepEqual(puro(g.UPBackup.validarRegistro('up_universidade_v1', ok)), []);
  const antigo = JSON.parse(JSON.stringify(ok)); ['rascunhos', 'blocos', 'pistas'].forEach(k => delete antigo.percursoPiloto['M01.U01@v2'][k]);
  assert.deepEqual(puro(g.UPBackup.validarRegistro('up_universidade_v1', antigo)), [], 'backup antigo, sem os campos novos, continua aceito');
  const ruim = JSON.parse(JSON.stringify(ok)); ruim.percursoPiloto['M01.U01@v2'].rascunhos = 'x';
  assert.ok(g.UPBackup.validarRegistro('up_universidade_v1', ruim).some(e => /rascunhos do piloto/.test(e)));
});
