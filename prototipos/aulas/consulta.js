// Procura nas aulas do App e devolve trechos copiados, com a origem. Função pura: sem rede, gravação ou geração de texto.
(raiz => {
  'use strict';
  const VAZIAS = new Set(('a o as os um uma uns umas de do da dos das em no na nos nas por pelo pela para pra com sem sobre entre e ou que se ao aos meu minha seu sua ' +
    'eu voce ele ela isso isto esse essa este esta aquele aquela me te lhe nao sim ja mais menos muito pouco ser e sao foi era foram estar esta estao tem ter ha qual quais quem quando onde como ' +
    'porque quanto quantos quantas explique explica explicar diga dizer fale falar significa significado quer defina definicao conceito exemplo exemplos diferenca relacao relaciona ligacao aula aulas acordo segundo ' +
    'pode posso podemos devo preciso serve algo alguem coisa oi ola bem bom boa dia tarde noite obrigado obrigada tudo caracteristica caracteristicas todo toda todos todas cada mesmo mesma tambem so apenas entao assim faz fazer').split(' '));
  const IGUAIS = { perceb: 'percep', acredi: 'crenca', crer: 'crenca', cre: 'crenca', creio: 'crenca', cienti: 'cienci', false: 'falsea', falsif: 'falsea', refuta: 'refuta', ilusao: 'ilusao', ilusoe: 'ilusao',
    opinio: 'opinia', opinia: 'opinia', razoes: 'razao', observ: 'observ', saber: 'conhec', sabemo: 'conhec' };
  const limpo = t => String(t).toLowerCase().normalize('NFD').replace(/\p{Mn}/gu, '');
  function raizDe(p) {
    let r = p.replace(/(?:oes|aes|ais|eis)$/, m => ({ oes: 'ao', aes: 'ao', ais: 'al', eis: 'el' })[m]).replace(/s$/, '').slice(0, 6);
    return IGUAIS[r] || r;
  }
  // No currículo a comparação é mais estrita: "racionalismo" não pode cair em "números racionais".
  const longos = t => new Set((limpo(t).match(/[\p{L}]+/gu) || []).filter(p => p.length > 3 && !VAZIAS.has(p)).map(p => p.replace(/s$/, '').slice(0, 9)));
  const termos = t => new Set((limpo(t).match(/[\p{L}\d]+/gu) || []).filter(p => !VAZIAS.has(p) && (p.length > 2 || /\d/.test(p))).map(raizDe));

  function preparar(base) {
    const itens = base.map(b => ({ b, titulo: termos(b.t), corpo: termos(b.x), pergunta: termos(b.q || '') }));
    const vezes = new Map();
    for (const i of itens) for (const x of new Set([...i.titulo, ...i.corpo, ...i.pergunta])) vezes.set(x, (vezes.get(x) || 0) + 1);
    // Assunto: palavra que dá título a um verbete ou a um autor. Pesa o dobro; palavra que não existe nas aulas pesa pouco.
    const assuntos = new Set(itens.filter(i => ['glossario', 'autor'].includes(i.b.tipo)).flatMap(i => [...i.titulo]));
    return { itens, assuntos, peso: x => vezes.has(x) ? Math.log(1 + itens.length / (vezes.get(x) + 1)) * (assuntos.has(x) ? 2 : 1) : 1 };
  }
  // Quanto da pergunta o trecho cobre (0 a 1), com bônus quando o título ou a pergunta da aula é o próprio assunto.
  function nota(idx, busca, i) {
    let total = 0, coberto = 0;
    for (const x of busca) { const p = idx.peso(x); total += p; if (i.titulo.has(x) || i.corpo.has(x) || i.pergunta.has(x)) coberto += p; }
    if (!coberto) return 0;
    const fracao = alvo => alvo.size ? [...alvo].filter(x => busca.has(x)).length / alvo.size : 0;
    const base = coberto / total;
    return base + 0.5 * base * fracao(i.titulo) + 0.6 * base * fracao(i.pergunta) + 0.1 * fracao(i.corpo);
  }
  const PREFERE = [[/^\s*quem\b/, 'autor'], [/\bo que (?:e|sao|significa|quer dizer)\b|\bdefin/, 'glossario']];
  const parecidos = (a, b) => { const x = termos(a), y = termos(b), c = [...x].filter(k => y.has(k)).length; return c / Math.max(1, Math.min(x.size, y.size)) > 0.7; };

  function consultar(idx, pergunta) {
    const vazio = { tipo: 'nada', principal: null, mais: [], ligacoes: [] };
    if (typeof pergunta !== 'string' || pergunta.length > 500) return vazio;
    const busca = termos(pergunta), p = limpo(pergunta);
    if (!busca.size) return vazio;
    const assunto = [...busca].filter(x => idx.assuntos.has(x)), trata = i => !assunto.length || assunto.some(x => i.titulo.has(x) || i.corpo.has(x) || i.pergunta.has(x));
    // Sem assunto conhecido, palavra desconhecida volta a pesar: é o sinal de que a pergunta é de fora das aulas.
    if (!assunto.length) idx = { ...idx, peso: (p => x => p(x) === 1 ? 6 : p(x))(idx.peso) };
    const minimo = assunto.length ? 0.5 : 0.6;
    const prefere = (PREFERE.find(([r]) => r.test(p)) || [])[1];
    const notas = idx.itens.map(i => ({ b: i.b, i, n: nota(idx, busca, i) + (i.b.tipo === prefere && [...i.titulo].some(x => busca.has(x)) ? 0.4 : 0) + (i.b.origem === 'aula' ? 0.05 : i.b.tipo === 'resumo' ? -0.15 : 0) }))
      .filter(x => x.n > 0).sort((a, b) => b.n - a.n || a.b.id - b.b.id);
    const futuras = notas.filter(x => x.b.tipo === 'futura' && cobre(idx, busca, x.i) >= 0.6 && [...longos(pergunta)].some(k => longos(x.b.t + ' ' + x.b.x).has(k))).slice(0, 2).map(x => x.b);
    const bons = notas.filter(x => x.b.origem !== 'curriculo' && !['relacao', 'ligacao'].includes(x.b.tipo) && trata(x.i) && cobre(idx, busca, x.i) >= minimo);
    if (!bons.length) {
      // "Diferença entre A e B": nenhum trecho cobre os dois, mas o glossário tem cada um.
      const partes = [...busca].map(x => notas.find(k => k.b.tipo === 'glossario' && k.i.titulo.has(x)));
      if (busca.size > 1 && partes.every(Boolean)) bons.push(...new Set(partes));
    }
    if (!bons.length) return futuras.length ? { tipo: 'futura', principal: null, mais: [], ligacoes: futuras } : { ...vazio, perto: (notas.find(x => x.b.tipo === 'glossario' && assunto.some(a => x.i.titulo.has(a))) || {}).b || null };
    // "Diferença entre A e B": as definições dos dois vêm primeiro.
    const definicoes = /\bdiferenca\b/.test(p) ? [...busca].map(x => notas.find(k => k.b.tipo === 'glossario' && k.i.titulo.has(x))).filter(Boolean) : [];
    if (definicoes.length > 1) bons.unshift(...new Set(definicoes));
    const principal = bons[0].b, mais = [];
    for (const { b } of bons.slice(1)) if (mais.length < 2 && ![principal, ...mais].some(m => parecidos(m.x, b.x))) mais.push(b);
    // Ligações: o mesmo assunto em outra unidade, as relações do mapa e onde ele volta no currículo.
    const jaTem = [principal, ...mais], ligacoes = [], outra = notas.find(x => x.b.origem === 'aula' && x.b.u !== principal.u && x.b.tipo !== 'exemplo' && cobre(idx, busca, x.i) >= 0.6 && !jaTem.some(m => parecidos(m.x, x.b.x)));
    if (outra) ligacoes.push(outra.b);
    const relacao = notas.find(x => ['relacao', 'ligacao'].includes(x.b.tipo) && cobre(idx, busca, x.i) >= 0.6);
    if (relacao) ligacoes.push(relacao.b);
    return { tipo: 'achou', principal, mais, ligacoes: [...ligacoes, ...futuras.slice(0, 1)] };
  }
  function cobre(idx, busca, i) {
    let total = 0, c = 0;
    for (const x of busca) { const p = idx.peso(x); total += p; if (i.titulo.has(x) || i.corpo.has(x) || i.pergunta.has(x)) c += p; }
    return c / total;
  }
  const api = Object.freeze({ preparar, consultar });
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else raiz.UPConsultaAulas = api;
})(globalThis);
