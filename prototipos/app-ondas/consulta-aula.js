// Consulta somente leitura de λ = v/f. Porta de integracao/{interprete,calculo,consulta}.py (configuração B).
// Função pura: sem rede, sem gravação, sem modelo de linguagem. Contrato: docs/CONTRATO_APP_LEITURA.md.
(raiz => {
  'use strict';
  const MAX_PERGUNTA = 500;
  const GRANDEZAS = { v: 'velocidade|rapidez', f: 'frequencia', l: 'comprimentos?(?: de onda)?|tamanho da onda|lambda|λ' };
  const NUMERO = '(\\d{1,3}(?:\\.\\d{3})+(?:,\\d+)?|\\d+(?:[.,]\\d+)?)\\s*(km/h|km/s|m/s|khz|mhz|hz|cm|mm|m)\\b';
  const PASSA = new RegExp('\\bpass\\w+\\s+(?:de\\s+' + NUMERO + '\\s+)?(?:para|a)\\s+' + NUMERO);
  const MUDANCAS = [
    [/\b(?:dobr|duplic)\w*/, '2'], [/\btriplic\w*/, '3'], [/\bquadruplic\w*/, '4'],
    [/\bmetade\b/, '1/2'], [/\bum terco\b/, '1/3'], [/\bum quarto\b/, '1/4'],
    [/\b(?:constante|fix[ao]|igual|inalterad[ao]|nao mud\w+|nao vari\w+|nao se alter\w+|permanec\w+|mant\w+|a mesma|o mesmo)\b/, '1']
  ];
  const PERGUNTA = /\b(?:qual|quais|quanto|quantas|o que|como|calcule|determine|encontre|em que|ache|descubra|obtenha|preciso|quero)\b|^\s*(?:(?:e|a|com|em)\s+)?que\b/;
  // Verbo logo antes da grandeza: "se eu quadruplicar a frequência", "mantendo a velocidade".
  const ANTES = [[/\b(?:dobr|duplic)\w*\s+(?:a|o)?\s*$/, '2'], [/\btriplic\w*\s+(?:a|o)?\s*$/, '3'], [/\bquadruplic\w*\s+(?:a|o)?\s*$/, '4'], [/\bmant\w+\s+(?:a|o)?\s*$/, '1']];
  const VEZES = /\b(\d{1,4}|duas|tres|quatro|cinco|dez) vezes (maior|menor)\b/;
  const POR_EXTENSO = { duas: '2', tres: '3', quatro: '4', cinco: '5', dez: '10' };
  const DITO = new RegExp('^\\s*(?:(?:da onda|do som|da luz|e|de|vale|for|igual a|=|:)\\s*){0,3}' + NUMERO);
  const E_A = /^\s*e\s+(?:a|o)?\s*$/;
  const decimal = n => (/^\d{1,3}(?:\.\d{3})+(?:,\d+)?$/.test(n) ? n.replaceAll('.', '') : n).replace(',', '.');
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
    let pendentes = [], usado = 0, levado = null;
    lista.forEach(([inicio, fim, g], i) => {
      const limite = i + 1 < lista.length ? lista[i + 1][0] : trecho.length;
      const cauda = trecho.slice(fim, limite), antes = trecho.slice(usado, inicio);
      const verbo = ANTES.find(([p]) => p.test(antes));
      levado = verbo ? verbo[1] : E_A.test(antes) ? levado : null;
      usado = fim;
      if (levado) { saida.push({ grandeza: g, fator: levado }); return; }
      pendentes.push(g);
      const passa = PASSA.exec(cauda);
      if (passa) {
        const por = (momento, n, u) => saida.push({ grandeza: g, momento, valor: decimal(n), unidade: NOME_UNIDADE[u] || u });
        if (passa[1]) por('inicial', passa[1], passa[2]);
        por('final', passa[3], passa[4]);
        pendentes = [];
        return;
      }
      const dito = DITO.exec(cauda);
      if (dito) { saida.push({ grandeza: g, momento: 'inicial', valor: decimal(dito[1]), unidade: NOME_UNIDADE[dito[2]] || dito[2] }); pendentes = []; return; }
      const vezesQue = VEZES.exec(cauda), achou = MUDANCAS.find(([p]) => p.test(cauda));
      let fator = achou ? achou[1] : null;
      if (vezesQue) { const n = POR_EXTENSO[vezesQue[1]] || vezesQue[1]; fator = /^0+$/.test(n) ? null : vezesQue[2] === 'maior' ? n : '1/' + n; }
      if (fator) {
        // O verbo já foi usado por esta grandeza; não vale também para a seguinte.
        if (/\b(?:dobr|duplic|triplic|quadruplic|mant)\w*\s+(?:a|o)?\s*$/.test(cauda)) usado = limite;
        for (const p of pendentes) saida.push({ grandeza: p, fator });
        pendentes = [];
      } else if (!E_A.test(cauda)) pendentes = [];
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
        // "com", "para" e parecidas só começam uma declaração depois da grandeza pedida.
        const alvos = mencoes(consulta), se = /\b(?:se|quando|caso)\b/.exec(consulta);
        const depois = /\b(?:com|para|sendo|sabendo|dad[ao]s?|mantendo)\b/g;
        depois.lastIndex = alvos.length ? alvos[0][1] : consulta.length;
        const com = alvos.length ? depois.exec(consulta) : null;
        const corte = Math.min(se ? se.index : consulta.length, com ? com.index : consulta.length);
        declaracao += ' ' + consulta.slice(corte);
        consulta = consulta.slice(0, corte);
        const m = mencoes(consulta);
        if (m.length && alvo === null) { alvo = m[0][2]; forma = /o que|como|quantas|em que|muda|varia/.test(consulta) ? 'fator' : 'valor'; }
      }
      mudancas.push(...mudancasDe(declaracao));
    }
    if (alvo === null) return null;
    const final = mudancas.some(m => m.momento !== 'inicial') || /\b(?:nov[ao]|final|depois)\b/.test(t);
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

  const PALAVRAS = { 1: 'não muda', 2: 'dobra', 3: 'triplica', 4: 'quadruplica', '1/2': 'cai pela metade', '1/3': 'cai para um terço', '1/4': 'cai para um quarto' };
  const mudanca = f => PALAVRAS[f] || `fica ${f} vezes o que era`;
  function formular(r) {
    if (r.tipo === 'valor') { const [n, d] = ler(r.valor_si); return `O valor é ${String(Number((Number(n) / Number(d)).toPrecision(6))).replace('.', ',')} ${r.unidade}.`; }
    if (r.tipo === 'fator') { const m = mudanca(r.fator); return m[0].toUpperCase() + m.slice(1) + '.'; }
    if (r.tipo === 'conflito') return 'As evidências não combinam. Qual delas vale?';
    if (!r.faltam.length) return 'Com esses valores a conta não existe (divisão por zero).';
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
  const BASE = { versao: 1, componentes: { interpretou: 'consulta-aula.js', calculou: 'consulta-aula.js', formulou: 'consulta-aula.js', guardou: 'nada' } };
  const nao = t => ({ ...BASE, tipo: 'nao_entendi', texto: t, premissas: [] });
  function pedidoValido(p) {
    return !!p && Object.hasOwn(UNIDADE, p.alvo) && ['valor', 'fator'].includes(p.forma) && ['inicial', 'final'].includes(p.momento)
      && Array.isArray(p.mudancas) && p.mudancas.length <= 20
      && aulaValida({ versao: 1, evidencias: p.mudancas.map((m, i) => ({ ...m, id: 'm' + i, fonte: 'pergunta' })) })
      && p.mudancas.every(m => ler('fator' in m ? m.fator : m.valor)[0] > 0n);   // zero ou negativo não faz sentido aqui
  }
  function calcular(aula, pedido, retiradas = []) {
    if (!aulaValida(aula)) return nao('Esta aula não está no formato que eu sei ler.');
    if (!pedidoValido(pedido)) return nao('Não consegui montar essa pergunta. Confira os valores.');
    const fora = new Set(retiradas), ativas = aula.evidencias.filter(e => !fora.has(e.id));
    const daPergunta = pedido.mudancas.map((m, i) => ({ ...m, id: 'pergunta:' + i, fonte: 'pergunta' }));
    const { ids, ...r } = resolver([...ativas, ...daPergunta], pedido.alvo, pedido.forma, pedido.momento);
    const fontes = new Map([...ativas, ...daPergunta].map(e => [e.id, e.fonte]));
    return { ...BASE, ...r, texto: formular(r), premissas: ids.map(id => ({ id, fonte: fontes.get(id) })) };
  }
  // Diz em palavras o que será calculado, para a pessoa confirmar antes.
  const artigo = g => (g === 'l' ? 'o ' : 'a ') + NOME[g];
  const dizer = m => artigo(m.grandeza) + ' ' + ('fator' in m ? mudanca(m.fator)
    : `${m.momento === 'inicial' ? 'vale' : 'passa a ser'} ${m.valor.replace('.', ',')} ${m.unidade}`);
  function descrever(pedido) {
    const partes = pedido.mudancas.map(dizer);
    const quer = pedido.forma === 'fator' ? `Como muda ${artigo(pedido.alvo)}`
      : `Quanto vale ${artigo(pedido.alvo)}` + (pedido.momento === 'final' ? ' depois da mudança' : partes.length ? ', sem nenhuma mudança' : '');
    return quer + '?' + (partes.length ? ` Você disse que ${partes.join(' e ')}.` : '');
  }
  // A operação por trás da resposta, em frações exatas; null se a resposta não usou a relação da aula.
  function conta(aula, pedido, retiradas = []) {
    const r = calcular(aula, pedido, retiradas), campo = pedido && pedido.forma === 'fator' ? 'fator' : 'valor_si';
    if (r.tipo !== 'valor' && r.tipo !== 'fator') return null;
    const usadas = new Set(r.premissas.map(p => p.id));
    if (!aula.evidencias.some(e => e.grandeza === 'relacao' && usadas.has(e.id))) return null;
    const [x, op, y] = { l: ['v', '÷', 'f'], v: ['l', '×', 'f'], f: ['v', '÷', 'l'] }[pedido.alvo];
    const a = calcular(aula, { ...pedido, alvo: x }, retiradas)[campo], b = calcular(aula, { ...pedido, alvo: y }, retiradas)[campo];
    return a && b ? { x, op, y, a, b, r: r[campo], forma: pedido.forma } : null;
  }
  const numero = f => { const [n, d] = ler(f); return String(Number((Number(n) / Number(d)).toPrecision(6))).replace('.', ','); };
  function mostrarConta(c, alvo) {
    const formula = `${NOME[alvo]} = ${NOME[c.x]} ${c.op} ${NOME[c.y]}`;
    if (c.forma === 'valor') return [formula, `${numero(c.a)} ${UNIDADE[c.x]} ${c.op} ${numero(c.b)} ${UNIDADE[c.y]} = ${numero(c.r)} ${UNIDADE[alvo]}`];
    return [formula, `${artigo(c.x)} ${mudanca(c.a)} e ${artigo(c.y)} ${mudanca(c.b)}`, `${c.a} ${c.op} ${c.b.includes('/') ? `(${c.b})` : c.b} = ${c.r}`];
  }
  // "O que é…": devolve a frase da própria aula, sem gerar texto. null se não for esse tipo de pergunta.
  function explicar(aula, pergunta) {
    if (typeof pergunta !== 'string' || pergunta.length > MAX_PERGUNTA || !Array.isArray(aula && aula.conceitos)) return null;
    const t = normalizar(pergunta);
    if (!/\b(?:o que (?:e|sao|significa|quer dizer)|expli\w+|defin\w+|significado|conceito)\b/.test(t)) return null;
    if (/\d|\b(?:acontece|ocorre|muda|fica|vale|se|quando|dobr\w*|triplic\w*)\b/.test(t)) return null;
    const achados = aula.conceitos.flatMap(c => c.termos.map(x => [normalizar(x), c])).filter(([x]) => new RegExp('(?<![\\p{L}])' + x.replace(/[^\p{L} ]/gu, '') + '(?![\\p{L}])', 'u').test(t));
    achados.sort((p, q) => q[0].length - p[0].length);
    return achados.length ? { ...BASE, tipo: 'trecho', texto: achados[0][1].texto, premissas: [{ id: achados[0][1].id, fonte: 'aula' }] } : null;
  }
  const entender = pergunta => typeof pergunta === 'string' && pergunta.length <= MAX_PERGUNTA ? interpretar(pergunta) : null;
  function consultar(aula, pergunta, retiradas = []) {   // sem confirmação: só para os testes
    const pedido = entender(pergunta);
    return pedido ? calcular(aula, pedido, retiradas) : nao('Não entendi a pergunta. Pode dizer qual grandeza quer saber?');
  }
  const api = Object.freeze({ interpretar: entender, descrever, dizer, calcular, conta, mostrarConta, mudanca, explicar, consultar });
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else raiz.UPConsultaAula = api;
})(globalThis);
