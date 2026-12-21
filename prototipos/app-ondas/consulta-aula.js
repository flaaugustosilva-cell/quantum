// Consulta somente leitura de λ = v/f. Porta de integracao/{interprete,calculo,consulta}.py (configuração B).
// Função pura: sem rede, sem gravação, sem modelo de linguagem. Contrato: docs/CONTRATO_APP_LEITURA.md.
(raiz => {
  'use strict';
  const MAX_PERGUNTA = 500;
  const GRANDEZAS = { v: 'velocidade', f: 'frequencia', l: 'comprimentos?(?: de onda)?|lambda|λ' };
  const NUMERO = '(\\d+(?:[.,]\\d+)?)\\s*(km/h|km/s|m/s|khz|mhz|hz|cm|mm|m)\\b';
  const PASSA = new RegExp('\\bpass\\w+\\s+(?:de\\s+' + NUMERO + '\\s+)?(?:para|a)\\s+' + NUMERO);
  const MUDANCAS = [
    [/\b(?:dobr|duplic)\w*/, '2'], [/\btriplic\w*/, '3'], [/\bquadruplic\w*/, '4'],
    [/\bmetade\b/, '1/2'], [/\bum terco\b/, '1/3'], [/\bum quarto\b/, '1/4'],
    [/\b(?:constante|fix[ao]|nao mud\w+|nao vari\w+|permanec\w+|mant\w+|a mesma|o mesmo)\b/, '1']
  ];
  const PERGUNTA = /\b(?:qual|quanto|quantas|o que|como|calcule|determine|encontre|em que)\b/;
  const NOME_UNIDADE = { hz: 'Hz', khz: 'kHz', mhz: 'MHz' };
  const NOME = { v: 'velocidade', f: 'frequência', l: 'comprimento de onda', relacao: 'relação λ = v/f' };
  const UNIDADE = { v: 'm/s', f: 'Hz', l: 'm' };

  // Frações exatas [numerador, denominador], com denominador positivo.
  const mdc = (a, b) => { while (b) [a, b] = [b, a % b]; return a < 0n ? -a : a; };
  const fr = (n, d = 1n) => { if (d < 0n) { n = -n; d = -d; } const m = mdc(n, d) || 1n; return [n / m, d / m]; };
  const vezes = (a, b) => fr(a[0] * b[0], a[1] * b[1]);
  const dividir = (a, b) => fr(a[0] * b[1], a[1] * b[0]);
  const igual = (a, b) => a[0] === b[0] && a[1] === b[1];
  const texto = a => a[1] === 1n ? String(a[0]) : a[0] + '/' + a[1];
  function ler(t) {
    const m = /^(-?\d{1,30})(?:\.(\d{1,30})|\/(\d{1,30}))?$/.exec(String(t));
    if (!m || (m[3] && BigInt(m[3]) === 0n)) throw new TypeError('número inválido');
    if (m[2]) return fr(BigInt(m[1] + m[2]), 10n ** BigInt(m[2].length));
    return fr(BigInt(m[1]), m[3] ? BigInt(m[3]) : 1n);
  }
  const SI = { 'm/s': [fr(1n), 'v'], 'km/s': [fr(1000n), 'v'], 'km/h': [fr(5n, 18n), 'v'], Hz: [fr(1n), 'f'], kHz: [fr(1000n), 'f'],
    MHz: [fr(1000000n), 'f'], m: [fr(1n), 'l'], cm: [fr(1n, 100n), 'l'], mm: [fr(1n, 1000n), 'l'] };

  // ---------------------------------------------------------------- interpretação
  const normalizar = t => t.toLowerCase().normalize('NFD').replace(/\p{Mn}/gu, '');
  function mencoes(trecho) {
    const achadas = [];
    for (const [g, p] of Object.entries(GRANDEZAS)) for (const m of trecho.matchAll(new RegExp(p, 'g'))) achadas.push([m.index, m.index + m[0].length, g]);
    return achadas.sort((a, b) => a[0] - b[0]);
  }
  function mudancasDe(trecho) {
    const lista = mencoes(trecho), saida = [];
    let pendentes = [];
    lista.forEach(([, fim, g], i) => {
      const cauda = trecho.slice(fim, i + 1 < lista.length ? lista[i + 1][0] : trecho.length);
      pendentes.push(g);
      const passa = PASSA.exec(cauda);
      if (passa) {
        const por = (momento, n, u) => saida.push({ grandeza: g, momento, valor: n.replace(',', '.'), unidade: NOME_UNIDADE[u] || u });
        if (passa[1]) por('inicial', passa[1], passa[2]);
        por('final', passa[3], passa[4]);
        pendentes = [];
        return;
      }
      const achou = MUDANCAS.find(([p]) => p.test(cauda));
      if (achou) { for (const p of pendentes) saida.push({ grandeza: p, fator: achou[1] }); pendentes = []; }
      else if (!/^\s*e\s+(?:a|o)?\s*$/.test(cauda)) pendentes = [];
    });
    return saida;
  }
  function interpretar(pergunta) {
    const t = normalizar(pergunta);
    let alvo = null, forma = null;
    const mudancas = [];
    for (const frase of t.split(/[.;?!](?!\d)|,(?!\d)/)) {
      const q = PERGUNTA.exec(frase);
      let declaracao = q ? frase.slice(0, q.index) : frase, consulta = q ? frase.slice(q.index) : '';
      if (consulta) {
        const se = /\b(?:se|quando|caso)\b/.exec(consulta);
        if (se) { declaracao += ' ' + consulta.slice(se.index + se[0].length); consulta = consulta.slice(0, se.index); } else declaracao += ' ';
        const m = mencoes(consulta);
        if (m.length && alvo === null) { alvo = m[0][2]; forma = /o que|como|quantas|em que/.test(consulta) ? 'fator' : 'valor'; }
      }
      mudancas.push(...mudancasDe(declaracao));
    }
    if (alvo === null) return null;
    const final = mudancas.length > 0 || /\b(?:nov[ao]|final|depois)\b/.test(t);
    return { alvo, forma, momento: final ? 'final' : 'inicial', mudancas };
  }

  // ---------------------------------------------------------------- cálculo
  class Conflito extends Error { constructor(ids) { super('evidências incompatíveis'); this.ids = ids; } }
  const unir = (...listas) => [...new Set(listas.flat())].sort();
  function resolver(evidencias, alvo, forma, momento) {
    const fatos = new Map();
    let relacao = null;
    const por = (chave, valor, ids) => {
      const f = fatos.get(chave);
      if (f) { if (!igual(f[0], valor)) throw new Conflito(unir(f[1], ids)); return false; }
      fatos.set(chave, [valor, ids]);
      return true;
    };
    const ligar = (produto, a, b, extra) => {
      const p = fatos.get(produto), x = fatos.get(a), y = fatos.get(b);
      let novo = false;
      if (x && y) novo = por(produto, vezes(x[0], y[0]), unir(x[1], y[1], extra)) || novo;
      if (p && x && x[0][0]) novo = por(b, dividir(p[0], x[0]), unir(p[1], x[1], extra)) || novo;
      if (p && y && y[0][0]) novo = por(a, dividir(p[0], y[0]), unir(p[1], y[1], extra)) || novo;
      return novo;
    };
    try {
      for (const e of evidencias) {
        if (e.grandeza === 'relacao') relacao = [e.id];
        else if ('fator' in e) por(e.grandeza + ' fator', ler(e.fator), [e.id]);
        else {
          const [escala, dimensao] = SI[e.unidade];
          if (dimensao !== e.grandeza) throw new Conflito([e.id]);
          por(e.grandeza + ' ' + e.momento, vezes(ler(e.valor), escala), [e.id]);
        }
      }
      for (let mudou = true; mudou;) {
        mudou = false;
        for (const g of 'vfl') mudou = ligar(g + ' final', g + ' inicial', g + ' fator', []) || mudou;
        if (relacao) for (const m of ['inicial', 'final', 'fator']) mudou = ligar('v ' + m, 'l ' + m, 'f ' + m, relacao) || mudou;
      }
    } catch (c) {
      if (c instanceof Conflito) return { tipo: 'conflito', ids: c.ids };
      throw c;
    }
    const m = forma === 'fator' ? 'fator' : momento, f = fatos.get(alvo + ' ' + m);
    if (f) return forma === 'fator' ? { tipo: 'fator', fator: texto(f[0]), ids: f[1] } : { tipo: 'valor', valor_si: texto(f[0]), unidade: UNIDADE[alvo], ids: f[1] };
    if (!relacao) return { tipo: 'pedir', faltam: ['relacao'], ids: [], condicional: null };
    const outras = [...'vfl'].filter(g => g !== alvo), faltam = outras.filter(g => !fatos.has(g + ' ' + m));
    const fator = fatos.get('f fator');
    const condicional = alvo === 'l' && faltam.join() === 'v' && fator && fator[0][0]
      ? `Se a velocidade não mudar, o comprimento de onda fica multiplicado por ${texto(dividir(fr(1n), fator[0]))}.` : null;
    return { tipo: 'pedir', faltam, ids: unir(...outras.filter(g => fatos.has(g + ' ' + m)).map(g => fatos.get(g + ' ' + m)[1]), relacao), condicional };
  }

  function formular(r) {
    if (r.tipo === 'valor') { const [n, d] = ler(r.valor_si); return `O valor é ${String(Number((Number(n) / Number(d)).toPrecision(6))).replace('.', ',')} ${r.unidade}.`; }
    if (r.tipo === 'fator') return r.fator === '1' ? 'Não muda.' : `Fica multiplicado por ${r.fator}.`;
    if (r.tipo === 'conflito') return 'As evidências não combinam. Qual delas vale?';
    return [`Falta informar: ${r.faltam.map(g => NOME[g]).join(' e ')}.`, r.condicional].filter(Boolean).join(' ');
  }

  // ---------------------------------------------------------------- contrato
  function aulaValida(aula) {
    if (!aula || aula.versao !== 1 || !Array.isArray(aula.evidencias) || aula.evidencias.length > 200) return false;
    const ids = new Set();
    return aula.evidencias.every(e => {
      if (!e || typeof e.id !== 'string' || !e.id || e.id.startsWith('pergunta:') || ids.has(e.id) || typeof e.fonte !== 'string' || !e.fonte) return false;
      ids.add(e.id);
      try {
        if (e.grandeza === 'relacao') return true;
        if (!Object.hasOwn(UNIDADE, e.grandeza)) return false;
        if ('fator' in e) return !!ler(e.fator);
        return ['inicial', 'final'].includes(e.momento) && Object.hasOwn(SI, e.unidade) && !!ler(e.valor);
      } catch { return false; }
    });
  }
  function consultar(aula, pergunta, retiradas = []) {
    const base = { versao: 1, componentes: { interpretou: 'consulta-aula.js', calculou: 'consulta-aula.js', formulou: 'consulta-aula.js', guardou: 'nada' } };
    const nao = t => ({ ...base, tipo: 'nao_entendi', texto: t, premissas: [] });
    if (!aulaValida(aula)) return nao('Esta aula não está no formato que eu sei ler.');
    if (typeof pergunta !== 'string' || pergunta.length > MAX_PERGUNTA) return nao(`A pergunta precisa ter até ${MAX_PERGUNTA} caracteres.`);
    const pedido = interpretar(pergunta);
    if (!pedido) return nao('Não entendi a pergunta. Pode dizer qual grandeza quer saber?');
    const fora = new Set(retiradas), ativas = aula.evidencias.filter(e => !fora.has(e.id));
    const daPergunta = pedido.mudancas.map((m, i) => ({ id: 'pergunta:' + i, fonte: 'pergunta', ...m }));
    const { ids, ...r } = resolver([...ativas, ...daPergunta], pedido.alvo, pedido.forma, pedido.momento);
    const fontes = new Map([...ativas, ...daPergunta].map(e => [e.id, e.fonte]));
    return { ...base, ...r, texto: formular(r), premissas: ids.map(id => ({ id, fonte: fontes.get(id) })) };
  }
  const api = Object.freeze({ consultar });
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else raiz.UPConsultaAula = api;
})(globalThis);
