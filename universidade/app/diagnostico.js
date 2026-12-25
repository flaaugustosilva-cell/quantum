// Diagnóstico do módulo inteiro, de alternativas (22/12/2026, pedido do Flavio). Dados: conteudo/diagnosticos/Mxx.js.
// Vem antes da primeira etapa do módulo. Não dá nota, não muda o domínio e não usa rede nem IA.
// O registro usa o mesmo formato dos pilotos da trilha, em S.percursoPiloto["Mxx.U00@vN"] (U00 = o módulo), para entrar na
// cópia dos estudos e na junção entre aparelhos sem formato novo.
(function (g) {
  'use strict';
  const PASSO = 'diagnostico', NAO_SEI = 'nao-sei', ID = /^[a-z0-9][a-z0-9-]*$/;
  const texto = v => typeof v === 'string' && v.trim().length > 0;

  // Devolve a lista de erros; vazia quando está tudo certo. opcoes: { codigos: [códigos do currículo] }
  function validar(d, opcoes) {
    const o = opcoes || {}, e = [];
    if (!d || typeof d !== 'object') return ['diagnóstico não é um objeto'];
    if (!/^M\d\d$/.test(d.modulo || '')) e.push('módulo inválido: ' + d.modulo);
    const pre = (d.modulo || '?') + ': ';
    if (!Number.isInteger(d.versao) || d.versao < 1) e.push(pre + 'versao deveria ser um inteiro ≥ 1');
    if (!texto(d.titulo) || !texto(d.instrucao)) e.push(pre + 'faltam título ou instrução');
    if (!Array.isArray(d.perguntas) || !d.perguntas.length) e.push(pre + 'sem perguntas');
    const ids = new Set();
    (Array.isArray(d.perguntas) ? d.perguntas : []).forEach((q, i) => {
      const p = pre + `pergunta ${i + 1} `, ops = Array.isArray(q.opcoes) ? q.opcoes.map(x => x[0]) : [];
      if (!ID.test(q.id || '') || ids.has(q.id)) e.push(p + 'com id inválido ou repetido'); ids.add(q.id);
      if (!texto(q.texto) || !texto(q.exp)) e.push(p + 'sem texto ou explicação');
      if (String(q.unidade || '').slice(0, 3) !== d.modulo || (o.codigos && !o.codigos.includes(q.unidade))) e.push(p + 'com unidade fora do módulo');
      if (ops.length < 2 || new Set(ops).size !== ops.length || !q.opcoes.every(x => texto(x[1]))) e.push(p + 'com opções inválidas');
      if (!ops.includes(q.certo) || ops.includes(NAO_SEI)) e.push(p + 'com resposta fora das opções');
    });
    return e;
  }

  // ctx: { S, esc, save, render, toast, today, unidadeDoc, codigos, ativa, irTrilha }
  function criar(ctx) {
    const { S, esc } = ctx, P = g.UPPercurso;
    const LISTA = (g.UP_DIAGNOSTICOS || []).filter(d => { const er = validar(d, { codigos: ctx.codigos }); if (er.length && g.console) console.error('Diagnóstico inválido; fica fora da trilha', er); return !er.length; });
    let aberto = '', i = 0; // tela aberta e pergunta atual; só na memória: ao reabrir, continua na primeira sem resposta
    let duvida = false; // "estou em dúvida", marcada antes de escolher
    const de = mod => LISTA.find(d => d.modulo === mod) || null;
    const chave = d => ({ codigo: d.modulo + '.U00', versao: d.versao, estado: 'piloto' });
    const ler = d => P.leRegistro(S, chave(d)), escolha = (r, q) => (r.escolhas[`${PASSO}:${q.id}`] || {}).primeira || '';
    const feito = d => !!(ler(d).passos[PASSO] || {}).feito;
    const respondidas = d => { const r = ler(d); return d.perguntas.filter(q => escolha(r, q)).length; };
    const primeiraVaga = d => { const r = ler(d), k = d.perguntas.findIndex(q => !escolha(r, q)); return k < 0 ? d.perguntas.length - 1 : k; };
    const porUnidade = d => { const r = ler(d), m = new Map(); d.perguntas.forEach(q => { const x = m.get(q.unidade) || { cod: q.unidade, certas: 0, total: 0, naoSei: 0, inseguro: 0 }; const e = r.escolhas[`${PASSO}:${q.id}`] || {}; x.total++; if (e.primeira === q.certo) x.certas++; if (e.primeira === NAO_SEI) x.naoSei++; else if (e.inseguro) x.inseguro++; m.set(q.unidade, x); }); return [...m.values()]; };
    // Falta fazer? Quem já concluiu alguma etapa da unidade antes de o diagnóstico existir não fica travado.
    const pendente = p => { const d = p && de(p.codigo.slice(0, 3)); return !!d && !feito(d) && !Object.values(P.leRegistro(S, p).passos).some(x => x && x.feito); };

    function viewNo(mod) {
      const d = de(mod); if (!d) return '';
      const f = feito(d), n = respondidas(d);
      return `<div class="tl-nos dg-no"><div class="tl-no-w"><button class="tl-no pc-no ${f ? 'feita' : 'atual'}" data-es="dg-abrir" data-v="${esc(mod)}" aria-label="${esc(d.titulo)}, ${f ? 'concluído' : 'disponível'}">${f ? '✓' : '?'}</button>
        <small>${esc(d.titulo)} · cerca de ${d.minutos} min</small><span class="pc-est pc-est-${f ? 'concluida' : 'disponivel'}">${f ? 'Concluído' : n ? `${n} de ${d.perguntas.length} respondidas` : 'Comece por aqui'}</span></div></div>`;
    }
    const barra = (d, n) => `<div class="tl-barra"><button class="tl-x" data-es="dg-sair" aria-label="Voltar à trilha">←</button>
      <div class="tl-prog" role="progressbar" aria-label="Perguntas respondidas" aria-valuemin="0" aria-valuemax="${d.perguntas.length}" aria-valuenow="${n}"><i style="width:${Math.round(n / d.perguntas.length * 100)}%"></i></div></div>`;
    function viewPergunta(d) {
      const r = ler(d), q = d.perguntas[i], e = escolha(r, q), total = d.perguntas.length, n = respondidas(d), inseg = e ? !!r.escolhas[`${PASSO}:${q.id}`].inseguro : duvida;
      return `${barra(d, n)}<div class="es-card dg-card"><small class="es-muted">${esc(d.titulo)} · Pergunta ${i + 1} de ${total}</small>
        ${i === 0 && !n ? `<p class="es-text">${esc(d.instrucao)}</p>` : ''}
        <h2 class="es-h3 dg-pergunta">${esc(q.texto)}</h2>
        <div class="dg-ops">${q.opcoes.concat([[NAO_SEI, 'Ainda não sei']]).map(([v, l]) => `<button class="es-btn es-ghost dg-op${e === v ? ' pc-escolhida' : ''}" data-es="dg-escolher" data-v="${esc(v)}" aria-pressed="${e === v}">${esc(l)}</button>`).join('')}</div>
        <button class="es-btn es-ghost es-sm dg-duvida${inseg ? ' pc-escolhida' : ''}" data-es="dg-duvida" aria-pressed="${inseg}">${inseg ? '☑' : '☐'} Estou em dúvida</button>
        <div class="es-row es-between">${i ? '<button class="es-btn es-ghost es-sm" data-es="dg-anterior">← Anterior</button>' : '<span></span>'}
          ${n === total ? '<button class="es-btn es-primary" data-es="dg-concluir">Concluir diagnóstico</button>' : e ? '<button class="es-btn es-primary es-sm" data-es="dg-proxima">Próxima →</button>' : ''}</div></div>`;
    }
    function viewResultado(d) {
      const r = ler(d), us = porUnidade(d), rot = x => x.certas === x.total && !x.inseguro ? ['Tentar um desafio', 'es-b4'] : x.certas ? ['Conferir com outro exemplo', 'es-b3'] : ['Começar pela introdução', ''];
      const nome = (q, v) => v === NAO_SEI ? 'Ainda não sei' : (q.opcoes.find(x => x[0] === v) || [])[1] || '';
      return `${barra(d, d.perguntas.length)}<div class="es-card dg-resultado"><h2 class="es-h2">Seu ponto de partida</h2>
        <p class="es-text">Isto não é nota nem mostra domínio. São só duas perguntas por unidade. Serve para saber como começar cada uma.</p>
        <div class="es-mini">${us.map(x => { const [t, c] = rot(x); return `<div class="es-mrow"><div><b>${esc((ctx.unidadeDoc(x.cod) || {}).titulo || x.cod)}</b><small>${x.certas} de ${x.total}${x.naoSei ? ` · ${x.naoSei} "ainda não sei"` : ''}${x.inseguro ? ` · ${x.inseguro} em dúvida` : ''}</small></div><span class="es-badge ${c}">${t}</span></div>`; }).join('')}</div>
        <button class="es-btn es-primary es-full" data-es="dg-seguir">Ir para a trilha</button>
        <details class="es-details"><summary>Ver as respostas</summary>${d.perguntas.map((q, k) => { const e = escolha(r, q), ok = e === q.certo; return `<div class="pc-item dg-resp"><p class="es-text"><b>${k + 1}.</b> ${esc(q.texto)}</p>
          <p class="es-text">${ok ? '✓ Você acertou:' : 'Você marcou:'} ${esc(nome(q, e))}${ok ? '' : `<br>Resposta: <b>${esc(nome(q, q.certo))}</b>`}</p><p class="es-muted">${esc(q.exp)}</p></div>`; }).join('')}</details></div>`;
    }
    function view() { const d = de(aberto); return !d ? '' : feito(d) ? viewResultado(d) : viewPergunta(d); }
    function abrir(mod) { const d = de(mod); if (!d) return; aberto = mod; i = primeiraVaga(d); S.pcPasso = ''; S.tab = 'percurso'; tela(); }
    const tela = () => { ctx.save(); ctx.render(); g.scrollTo && g.scrollTo(0, 0); };
    const fechar = () => { aberto = ''; };

    function clique(el) {
      const a = el.dataset.es, v = el.dataset.v;
      if (a === 'dg-abrir') { abrir(v); return true; }
      const d = de(aberto); if (!d) return a.startsWith('dg-');
      if (a === 'dg-sair' || a === 'dg-seguir') { fechar(); ctx.irTrilha(); return true; }
      if (feito(d)) return true; // concluído: as respostas ficam como estão
      if (a === 'dg-anterior') { i = Math.max(0, i - 1); duvida = false; tela(); return true; }
      if (a === 'dg-proxima') { i = Math.min(d.perguntas.length - 1, i + 1); duvida = false; tela(); return true; }
      if (a === 'dg-duvida') {
        const x = P.regDe(S, chave(d)).escolhas[`${PASSO}:${d.perguntas[i].id}`];
        if (!x) duvida = !duvida; else if (x.inseguro) delete x.inseguro; else if (x.primeira !== NAO_SEI) x.inseguro = true;
        ctx.save(); ctx.render(); return true;
      }
      if (a === 'dg-escolher') {
        const q = d.perguntas[i]; if (v !== NAO_SEI && !q.opcoes.some(x => x[0] === v)) return true;
        const ant = P.regDe(S, chave(d)).escolhas, k = `${PASSO}:${q.id}`, inseg = v !== NAO_SEI && (ant[k] ? !!ant[k].inseguro : duvida);
        ant[k] = Object.assign({ primeira: v, em: new Date().toISOString() }, inseg ? { inseguro: true } : {}); duvida = false;
        if (i < d.perguntas.length - 1) i++;
        tela(); return true;
      }
      if (a === 'dg-concluir') {
        if (respondidas(d) < d.perguntas.length) { i = primeiraVaga(d); tela(); ctx.toast('Falta responder esta.'); return true; }
        P.regDe(S, chave(d)).passos[PASSO] = { feito: ctx.today() }; tela(); return true;
      }
      return a.startsWith('dg-');
    }
    // Resultado de uma unidade, só depois de concluído (escolhe a pergunta de abertura dela). Não é nível de domínio.
    const unidade = cod => { const d = de(String(cod).slice(0, 3)); return d && feito(d) ? porUnidade(d).find(x => x.cod === cod) || null : null; };
    return { unidade, de, pendente, feito, viewNo, view, abrir, fechar, clique, porUnidade };
  }
  g.UPDiagnostico = Object.freeze({ validar, criar, NAO_SEI });
})(typeof window !== 'undefined' ? window : globalThis);
