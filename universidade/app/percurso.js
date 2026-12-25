// Universidade Pessoal — trilha interativa da Universidade (Etapa 03, 19/12/2026).
// Percurso principal, aprofundamento opcional e recuperação específica; Laboratório; acompanhamento pedagógico
// (conclusão, domínio NA/D0–D5, retenção e transferência separados); "Copiar resumo para avaliação".
//
// Regras (Documentos v1.4, 23/12/2026):
// - Os percursos vêm de conteudo/percursos/Mxx.Uyy.js. Uma unidade nova entra só com dados validados (o build confere);
//   a tela não precisa mudar.
// - A primeira resposta do estudante fica guardada como original; correções e ajudas são registradas à parte, com data.
// - Material pendente (sem verificação) não pode ser marcado como concluído. Nada é inventado para cobrir lacunas.
// - Domínio nunca é inferido de etapas feitas, acertos ou XP. D3 ou mais exige evidência de tarefa inédita feita sem
//   ajuda relevante. Não há XP na Universidade.
// - Tudo fica neste aparelho, dentro do registro da Universidade (up_universidade_v1), coberto pelo backup:
//   percurso oficial ("aprovado") em S.percurso[código]; piloto em S.percursoPiloto["código@vN"], separado por versão.
//   Respostas, conclusão, domínio, revisões e transferência do piloto NUNCA são atribuídos ao percurso oficial; quando
//   o conteúdo aprovado entra, o oficial começa vazio e o piloto fica preservado, só para consulta. Os registros
//   antigos da unidade (S.un, estudo em conversa) também não são tocados pela trilha.
// - Unidade ativa (em estudo) ≠ unidade disponível: começa em M01.U01 (S.trilhaAtiva) e só avança no percurso oficial,
//   depois da devolutiva.
// Funções puras (validar, materialDe, proximoPasso, resumoTexto...) funcionam em Node para os testes.
(function (g) {
  'use strict';
  const TIPOS_PASSO = ['registro', 'classificar', 'fontes', 'laboratorio', 'avaliacao'];
  const SONDA = 'sondagem'; // chave das respostas da sondagem de abertura
  const SECOES = { passos: 'principal', aprofundamento: 'aprofundamento', recuperacao: 'recuperacao' };
  const TIPOS_MATERIAL = ['Artigo', 'Livro', 'Texto', 'Vídeo', 'Áudio', 'Filme', 'Série', 'Música', 'Demonstração', 'Atividade', 'Enciclopédia'];
  const VS = ['V0', 'V1', 'V2', 'V3', 'V4'];
  const METAS = ['D1', 'D2', 'D3', 'D4', 'D5'];
  const NIVEIS_T = [['T0', 'Sem transferência'], ['T1', 'Transferência próxima, com apoio'], ['T2', 'Transferência próxima, sem apoio'],
    ['T3', 'Transferência para contexto diferente'], ['T4', 'Transferência distante ou criativa']];
  const ORIGENS_AJUDA = ['Q (IA)', 'ChatGPT', 'Gemini', 'Livro ou fonte', 'Pessoa', 'Outra'];
  const ID = /^[a-z0-9][a-z0-9-]*$/;
  const OBRIGATORIOS = ['id', 'titulo', 'objetivo', 'instrucao', 'recurso', 'ferramenta', 'evidencia'];
  const INTERVALOS_PADRAO = [1, 7, 30, 90];
  const ehObj = v => !!v && typeof v === 'object' && !Array.isArray(v);
  const texto = v => typeof v === 'string' && v.trim().length > 0;
  const todosPassos = p => [].concat(p.passos || [], p.aprofundamento || [], p.recuperacao || []);
  // Piloto v2 (21/12/2026): os campos de uma etapa podem vir da própria etapa, dos blocos progressivos da aula e dos
  // campos que aparecem depois de um exercício. Todos usam a mesma chave "etapa:campo" no registro.
  const camposDe = s => [].concat(s.campos || [], ...(s.blocos || []).map(b => b.campos || []), s.camposDepois || []);
  // Piloto v3 (22/12/2026): um bloco pode ter perguntas de toque (itens com as próprias opções) antes de pedir escrita.
  const itensBloco = s => [].concat(...(s.blocos || []).map(b => b.itens || []));
  const obrigatorios = s => camposDe(s).filter(c => !c.opcional);
  // Marcação mínima nos textos do percurso: **negrito**. O texto é escapado antes; nenhuma outra marcação passa.
  // Com "termos" (v3.1), a palavra em negrito que tem definição vira um botão que abre a explicação ali mesmo.
  const marcar = (esc, t, termos) => esc(t).replace(/\*\*(.+?)\*\*/g, (_, x) => { const k = x.toLowerCase();
    return termos && Object.prototype.hasOwnProperty.call(termos, k) ? `<button type="button" class="pc-termo" data-es="pc-termo" data-v="${k}" aria-expanded="false">${x}</button>` : `<b>${x}</b>`; });
  // Piloto v3.1 (23/12/2026). Pergunta com 3 opções ou mais: depois de um erro dá para tentar mais uma vez. A primeira
  // escolha continua guardada e é ela que conta no resumo. "palpite" não tem certo nem errado.
  const opcoesDe = (s, it) => it.opcoes || (s && s.opcoes) || [];
  const errou = (it, e) => !!e && !it.palpite && e.primeira !== it.certo;
  const podeTentar = (s, it, e) => errou(it, e) && !e.segunda && opcoesDe(s, it).length > 2;
  const itensDe = s => (s.itens || []).concat(itensBloco(s));
  const itemPronto = (r, s, it) => { const e = (r.escolhas || {})[`${s.id}:${it.id}`]; return !!e && !podeTentar(s, it, e); };
  const ehListaTexto = l => Array.isArray(l) && l.length > 0 && l.every(texto);

  // ---------------------------------------------------------------- validação (também no build: fonte/build_app.py)
  // opcoes: { codigos: [códigos do currículo], catalogo: [ids de conteudo/complementos.js] }
  function validar(p, opcoes) {
    const o = opcoes || {}, e = [];
    if (!ehObj(p)) return ['percurso não é um objeto'];
    const cod = p.codigo;
    if (!/^M\d\d\.U\d\d$/.test(cod || '')) e.push('codigo inválido: ' + cod);
    else if (o.codigos && !o.codigos.includes(cod)) e.push(cod + ': unidade não existe no currículo');
    const pre = (cod || '?') + ': ';
    if (!Number.isInteger(p.versao) || p.versao < 1) e.push(pre + 'versao deveria ser um inteiro ≥ 1');
    if (!['piloto', 'aprovado'].includes(p.estado)) e.push(pre + 'estado deveria ser "piloto" ou "aprovado"');
    if (!texto(p.pergunta)) e.push(pre + 'falta a pergunta central');
    const objs = new Set();
    if (!Array.isArray(p.objetivos) || !p.objetivos.length) e.push(pre + 'faltam objetivos');
    (p.objetivos || []).forEach((x, i) => {
      if (!ehObj(x) || !ID.test(x.id || '')) { e.push(pre + `objetivo ${i + 1} sem id válido`); return; }
      if (objs.has(x.id)) e.push(pre + 'objetivo repetido ' + x.id);
      objs.add(x.id);
      if (!texto(x.texto)) e.push(pre + `objetivo ${x.id} sem texto`);
      if (x.meta !== undefined && !METAS.includes(x.meta)) e.push(pre + `objetivo ${x.id}: meta inválida ${x.meta}`);
    });
    if (!Array.isArray(p.passos) || !p.passos.length) e.push(pre + 'o percurso principal (passos) está vazio');
    const ids = new Set(), classificar = new Set();
    Object.entries(SECOES).forEach(([sec, camada]) => {
      if (p[sec] !== undefined && !Array.isArray(p[sec])) { e.push(pre + sec + ' deveria ser uma lista'); return; }
      (p[sec] || []).forEach((s, i) => {
        const q = pre + `${sec}[${i}] `;
        if (!ehObj(s)) { e.push(q + 'não é um objeto'); return; }
        OBRIGATORIOS.forEach(k => { if (!texto(s[k])) e.push(q + 'falta ' + k); });
        if (s.id !== undefined && !ID.test(s.id)) e.push(q + 'id inválido ' + s.id);
        if (ids.has(s.id)) e.push(pre + 'etapa repetida ' + s.id);
        ids.add(s.id);
        if (!(typeof s.duracao === 'number' && s.duracao > 0)) e.push(q + 'duracao deveria ser minutos (> 0)');
        if (s.camada !== camada) e.push(q + `camada deveria ser "${camada}"`);
        if (!TIPOS_PASSO.includes(s.tipo)) e.push(q + 'tipo inválido ' + s.tipo);
        (s.objetivos || []).forEach(x => { if (!objs.has(x)) e.push(q + 'objetivo inexistente ' + x); });
        const figuraOk = (x, onde) => { if (x.figura !== undefined && (!ID.test(x.figura || '') || (g.UPFiguras && !g.UPFiguras.NOMES.includes(x.figura)))) e.push(q + `${onde}: figura inexistente ${x.figura}`); };
        figuraOk(s, 'etapa');
        if (s.adiavel !== undefined && !(s.adiavel === true && s.tipo === 'laboratorio' && s.camada === 'principal')) e.push(q + 'adiavel só vale para laboratório do percurso principal');
        if (s.relembrar !== undefined && !(Array.isArray(s.relembrar) && s.relembrar.every(x => ehObj(x) && texto(x.rotulo) && /^[a-z0-9-]+:[a-z0-9-]+$/.test(x.de || '')))) e.push(q + 'relembrar deveria ser [{ rotulo, de: "etapa:campo" }]');
        const campos = new Set();
        camposDe(s).forEach((c, k) => {
          if (!ehObj(c) || !ID.test(c.id || '') || !texto(c.rotulo)) e.push(q + `campo ${k + 1} precisa de id e rótulo`);
          else if (campos.has(c.id)) e.push(q + 'campo repetido ' + c.id); else campos.add(c.id);
        });
        if (itensDe(s).some(it => ehObj(it) && it.dica !== undefined && (!texto(it.dica) || it.palpite))) e.push(q + 'dica da pergunta deveria ser um texto, e palpite não tem dica');
        if (s.blocos !== undefined) {
          if (!Array.isArray(s.blocos) || !s.blocos.length) e.push(q + 'blocos deveria ser uma lista não vazia');
          const bids = new Set();
          (Array.isArray(s.blocos) ? s.blocos : []).forEach((b, k) => {
            if (!ehObj(b) || !ID.test(b.id || '') || !texto(b.titulo) || !ehListaTexto(b.texto)) { e.push(q + `bloco ${k + 1} precisa de id, título e texto`); return; }
            if (bids.has(b.id)) e.push(q + 'bloco repetido ' + b.id); bids.add(b.id);
            if (b.itens !== undefined && !(Array.isArray(b.itens) && b.itens.every(it => ehObj(it) && ID.test(it.id || '') && texto(it.texto) && texto(it.exp) && Array.isArray(it.opcoes) && it.opcoes.length > 1 && (it.palpite ? it.certo === undefined : it.opcoes.some(x => x[0] === it.certo)))))
              e.push(q + `bloco ${b.id}: pergunta de toque precisa de id, texto, explicação, 2 opções ou mais e a resposta entre elas`);
            figuraOk(b, `bloco ${b.id}`);
            if (b.contraste !== undefined && !(ehObj(b.contraste) && ['ideia', 'sim', 'nao', 'porque'].every(k2 => texto(b.contraste[k2])))) e.push(q + `bloco ${b.id}: contraste precisa de ideia, sim, nao e porque`);
          });
          const iids = itensBloco(s).map(it => it && it.id); if (new Set(iids).size !== iids.length) e.push(q + 'pergunta de toque repetida');
        }
        if (s.consulta !== undefined) (Array.isArray(s.consulta) ? s.consulta : [null]).forEach((c, k) => {
          if (!ehObj(c) || !ID.test(c.id || '') || !texto(c.titulo)) { e.push(q + `consulta ${k + 1} precisa de id e título`); return; }
          if (c.texto !== undefined && !ehListaTexto(c.texto)) e.push(q + `consulta ${c.id}: texto deveria ser uma lista de parágrafos`);
          if (c.tabela !== undefined && !(ehObj(c.tabela) && Array.isArray(c.tabela.cab) && Array.isArray(c.tabela.linhas) && c.tabela.linhas.every(l => Array.isArray(l) && l.length === c.tabela.cab.length)))
            e.push(q + `consulta ${c.id}: tabela precisa de cab e linhas do mesmo tamanho`);
          if (c.fluxo !== undefined && !(Array.isArray(c.fluxo) && c.fluxo.every(l => Array.isArray(l) && l.length === 2 && l.every(texto)))) e.push(q + `consulta ${c.id}: fluxo deveria ser pares [de, para]`);
        });
        if (s.pistas !== undefined && !ehListaTexto(s.pistas)) e.push(q + 'pistas deveria ser uma lista de textos');
        if (s.pistas !== undefined && s.tipo === 'avaliacao') e.push(q + 'a avaliação não tem pistas');
        if (s.tipo === 'classificar') {
          classificar.add(s.id);
          const ops = (s.opcoes || []).map(x => x[0]);
          if (ops.length < 2) e.push(q + 'classificar precisa de pelo menos 2 opções');
          const its = new Set();
          (s.itens || []).forEach((it, k) => {
            if (!ehObj(it) || !ID.test(it.id || '') || !texto(it.texto)) { e.push(q + `item ${k + 1} precisa de id e texto`); return; }
            if (its.has(it.id)) e.push(q + 'item repetido ' + it.id);
            its.add(it.id);
            if (!(it.opcoes ? it.opcoes.map(x => x[0]) : ops).includes(it.certo)) e.push(q + `item ${it.id}: resposta fora das opções`);
          });
          if (!its.size) e.push(q + 'classificar sem itens');
        }
        if (s.tipo === 'fontes') (s.materiais || []).forEach((m, k) => {
          const qm = q + `material ${k + 1} `;
          if (!ehObj(m)) { e.push(qm + 'inválido'); return; }
          if (!texto(m.funcao)) e.push(qm + 'falta a função do material');
          if (m.pendente) return; // espaço reservado: será preenchido depois da curadoria
          if (m.ref !== undefined) { if (o.catalogo && !o.catalogo.includes(m.ref)) e.push(qm + 'ref inexistente no catálogo: ' + m.ref); }
          else {
            if (!TIPOS_MATERIAL.includes(m.tipo)) e.push(qm + 'tipo inválido ' + m.tipo);
            if (!texto(m.titulo) || !texto(m.autoria)) e.push(qm + 'faltam título e autoria');
            if (!/^https:\/\//.test(m.link || '')) e.push(qm + 'link precisa começar com https://');
            if (!VS.includes(m.verificacao)) e.push(qm + 'verificacao deveria ser V0–V4');
          }
          if (!ehObj(m.roteiro) || !['antes', 'durante', 'depois'].every(k2 => texto(m.roteiro[k2]))) e.push(qm + 'roteiro precisa de antes, durante e depois');
        });
      });
    });
    if (p.revisoesTarefas !== undefined && !(Array.isArray(p.revisoesTarefas) && p.revisoesTarefas.every(x => ehObj(x) && Number.isInteger(x.dias) && x.dias > 0 && texto(x.tarefa) && (x.depois === undefined || texto(x.depois)))))
      e.push(pre + 'revisoesTarefas deveria ser [{ dias, tarefa, depois? }]');
    (p.objetivos || []).forEach(o => { if (['criterio', 'critico', 'aplicar'].some(k => o[k] !== undefined) && !['criterio', 'critico', 'aplicar'].every(k => texto(o[k]))) e.push(pre + `objetivo ${o.id}: criterio, critico e aplicar vêm juntos`); });
    if (p.termos !== undefined && !(ehObj(p.termos) && Object.entries(p.termos).every(([k, v]) => k === k.toLowerCase() && !/[<>&"']/.test(k) && texto(v)))) e.push(pre + 'termos deveria ser { "palavra em minúsculas": "definição" }');
    // Sondagem ao abrir a unidade: a pergunta depende do diagnóstico ("um" = acertou 1 de 2; "dois" = acertou as 2).
    if (p.sondagem !== undefined && !(ehObj(p.sondagem) && ['um', 'dois'].every(k => { const it = p.sondagem[k]; return ehObj(it) && texto(it.texto) && texto(it.exp) && Array.isArray(it.opcoes) && it.opcoes.length > 2 && it.opcoes.some(x => x[0] === it.certo); })))
      e.push(pre + 'sondagem precisa das perguntas "um" e "dois", com 3 opções ou mais e a resposta entre elas');
    // "relembrar" aponta para uma resposta que existe.
    const chaves = new Set(todosPassos(p).filter(ehObj).flatMap(s => camposDe(s).concat(itensDe(s)).filter(ehObj).map(c => `${s.id}:${c.id}`)));
    todosPassos(p).filter(ehObj).forEach(s => (Array.isArray(s.relembrar) ? s.relembrar : []).forEach(x => { if (ehObj(x) && !chaves.has(x.de)) e.push(pre + `${s.id}: relembrar aponta para ${x.de}, que não existe`); }));
    todosPassos(p).forEach(s => {
      if (s && s.aparecequando !== undefined) {
        const m = /^erros:([a-z0-9-]+)$/.exec(s.aparecequando);
        if (!m || !classificar.has(m[1])) e.push(pre + `${s.id}: aparecequando deveria ser "erros:<etapa de classificar>"`);
      }
    });
    return e;
  }

  // ---------------------------------------------------------------- materiais
  // Junta o item do percurso com a ficha do catálogo (sem duplicar a obra) e diz o que falta para ficar pronto.
  function materialDe(item, catalogo) {
    const c = item.ref ? (catalogo || []).find(x => x.id === item.ref) || null : null;
    const m = {
      ref: item.ref || '', pendente: !!item.pendente || (!!item.ref && !c), funcao: item.funcao || '', tipos: item.tipos || [],
      tipo: item.tipo || (c && c.tipo) || '', titulo: item.titulo || (c && c.titulo) || '', autoria: item.autoria || (c && c.autor) || '',
      ano: item.ano || (c && c.ano) || '', link: item.link || (c && c.url) || '', paginas: item.paginas || '', minutos: item.minutos || '',
      acesso: item.acesso || (c ? (c.gratis === true ? 'Acesso livre' : c.gratis === false ? 'Pago' : '') : ''),
      verificacao: item.verificacao || (c && (c.verificacaoProposta || c.verificacao)) || '', extensao: item.extensao || '',
      roteiro: item.roteiro || null, aviso: (c && c.aviso) || '', alternativaManual: item.alternativaManual || (c && c.alternativaManual) || '',
      pendencias: (c && c.pendencias) || [], idioma: (c && c.idioma) || '',
      opcional: !!item.opcional, trecho: item.trecho || (c && c.trecho) || ''
    };
    return m;
  }
  function faltasMaterial(m) {
    if (m.pendente) return ['aguardando fonte verificada da curadoria'];
    const f = [];
    if (!m.autoria) f.push('autoria'); if (!m.link) f.push('link'); if (!m.paginas && !m.minutos) f.push('páginas ou minutos');
    if (!m.acesso) f.push('acesso'); if (!VS.includes(m.verificacao)) f.push('verificação V0–V4'); if (!m.extensao) f.push('extensão consultada');
    if (!m.roteiro || !['antes', 'durante', 'depois'].every(k => texto(m.roteiro[k]))) f.push('roteiro antes/durante/depois');
    return f;
  }

  // ---------------------------------------------------------------- registro do estudante (puro)
  const registroVazio = () => ({ passos: {}, respostas: {}, escolhas: {}, ajudas: [], devolutivas: [], transferencia: [], aval: {}, conclusao: null, revisoes: [], passoRev: 0, proxima: '',
    rascunhos: {}, blocos: {}, pistas: {} });
  // Onde fica o registro de um percurso: oficial em S.percurso[código]; piloto em S.percursoPiloto["código@vN"].
  const ondeFica = p => p.estado === 'piloto' ? { grupo: 'percursoPiloto', chave: `${p.codigo}@v${p.versao}` } : { grupo: 'percurso', chave: p.codigo };
  function regDe(S, p) {
    const o = ondeFica(p);
    if (!ehObj(S[o.grupo])) S[o.grupo] = {};
    if (!ehObj(S[o.grupo][o.chave])) S[o.grupo][o.chave] = registroVazio();
    const r = S[o.grupo][o.chave];
    ['passos', 'respostas', 'escolhas', 'aval', 'rascunhos', 'blocos', 'pistas'].forEach(k => { if (!ehObj(r[k])) r[k] = {}; });
    ['ajudas', 'devolutivas', 'transferencia', 'revisoes'].forEach(k => { if (!Array.isArray(r[k])) r[k] = []; });
    return r;
  }
  function leRegistro(S, p) {
    const o = ondeFica(p), r = ehObj(S[o.grupo]) && ehObj(S[o.grupo][o.chave]) ? S[o.grupo][o.chave] : null;
    return r ? Object.assign(registroVazio(), r) : registroVazio();
  }
  // Revisão em duas telas ("depois"): a previsão registrada para esta data. Vale só para a revisão marcada em r.proxima.
  const tarefaDaRevisao = (p, r) => { const l = p.revisoesTarefas || []; return r.proxima && l.length ? l[Math.min(r.passoRev || 0, l.length - 1)] : null; };
  const previsaoDe = r => ehObj(r.revAberta) && r.revAberta.proxima === r.proxima && texto(r.revAberta.resposta) ? r.revAberta : null;
  // Registros de piloto guardados para esta unidade, exceto o do próprio percurso (para consulta, nunca somados).
  function registrosPiloto(S, p) {
    const atual = ondeFica(p), l = ehObj(S.percursoPiloto) ? S.percursoPiloto : {};
    return Object.keys(l).filter(k => k.split('@')[0] === p.codigo && !(atual.grupo === 'percursoPiloto' && atual.chave === k)).sort()
      .map(k => { const r = Object.assign(registroVazio(), l[k]); return { chave: k, versao: k.split('@')[1] || '', etapas: Object.values(r.passos || {}).filter(x => x && x.feito).length,
        respostas: Object.values(r.respostas || {}).filter(x => x && x.original).length, avaliacoes: Object.values(r.aval || {}).reduce((n, h) => n + (Array.isArray(h) ? h.length : 0), 0),
        devolutivas: (r.devolutivas || []).length, transferencias: (r.transferencia || []).length, conclusao: r.conclusao && r.conclusao.data || '' }; });
  }
  const addDias = (iso, n) => { const d = new Date(iso + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
  // Estado de cada etapa do caminho principal: concluída, disponível (a próxima a fazer) ou pendente (depois dela).
  function estadosEtapas(p, r) {
    const prox = proximoPasso(p, r);
    return (p.passos || []).map(s => ({ id: s.id, estado: feito(r, s.id) ? 'concluida' : adiado(r, s.id) ? 'adiada' : prox && prox.id === s.id ? 'disponivel' : 'pendente' }));
  }
  function posicao(p, r) {
    const ps = p.passos || [], prox = proximoPasso(p, r), i = prox ? ps.findIndex(s => s.id === prox.id) : ps.length - 1;
    return { etapa: i + 1, total: ps.length, concluidas: ps.filter(s => feito(r, s.id)).length };
  }
  // 22/12/2026 (pedido do Flavio): a etapa seguinte só abre quando a atual é concluída. Etapa já feita continua aberta, e
  // as recuperações também (são ajuda, não etapa). O aprofundamento abre quando só faltar a avaliação.
  // Devolve o título do que falta concluir, ou '' quando está liberada. Só bloqueia a tela: nenhum registro muda.
  function bloqueio(p, r, s) {
    if (!s || s.camada === 'recuperacao' || feito(r, s.id) || adiado(r, s.id)) return '';
    const prox = proximoPasso(p, r);
    if (!prox || prox.id === s.id || adiado(r, prox.id)) return '';
    if (s.camada === 'principal') return prox.titulo;
    return prox.tipo === 'avaliacao' ? '' : prox.titulo;
  }
  const feito = (r, id) => !!(r.passos && r.passos[id] && r.passos[id].feito);
  // Prática adiada por falta de material (v3.1): libera a etapa seguinte, mas NÃO conta como feita. Volta a ser a próxima
  // quando o resto acabar.
  const adiado = (r, id) => !feito(r, id) && !!(r.passos && r.passos[id] && r.passos[id].adiado);
  const proximoPasso = (p, r) => { const f = (p.passos || []).filter(s => !feito(r, s.id)); return f.find(s => !adiado(r, s.id)) || f[0] || null; };
  const praticasPendentes = (p, r) => (p.passos || []).filter(s => adiado(r, s.id));
  function errosClassificar(p, r, id) {
    const s = todosPassos(p).find(x => x.id === id);
    if (!s || s.tipo !== 'classificar') return 0;
    return (s.itens || []).filter(it => { const e = (r.escolhas || {})[`${id}:${it.id}`]; return e && e.primeira !== it.certo; }).length;
  }
  const recuperacaoAtiva = (p, r, s) => { const m = /^erros:(.+)$/.exec(s.aparecequando || ''); return !!m && errosClassificar(p, r, m[1]) > 0; };
  function intervalosValidos(l) { return Array.isArray(l) && l.length === 4 && l.every((n, i) => Number.isInteger(n) && n >= 1 && n <= 365 && (!i || n > l[i - 1])); }

  // ---------------------------------------------------------------- resumo para avaliação (sem segredos)
  // Usa só o percurso, o status dos materiais e os registros de domínio/revisão desta unidade. Nunca lê outras chaves
  // do aparelho (ponte, chaves, configurações) nem anotações livres da Biblioteca.
  function resumoTexto(p, dados) {
    const d = dados || {}, r = Object.assign(registroVazio(), d.registro || {}), mat = d.mat || {}, cat = d.catalogo || [];
    const fd = iso => { if (!iso) return ''; const s = String(iso); const [y, m, dd] = s.slice(0, 10).split('-'); return `${dd}/${m}/${y}${s.length > 10 ? ' ' + s.slice(11, 16) : ''}`; };
    const resp = (s, c) => (r.respostas || {})[`${s.id}:${c.id}`];
    const atual = x => x.correcoes && x.correcoes.length ? x.correcoes[x.correcoes.length - 1].texto : x.original.texto;
    const erroTxt = (s, it) => { const e = r.escolhas[`${s.id}:${it.id}`]; return `  Errei: "${it.texto}" — marquei: ${rotuloEscolha(s, it, r)}${e.segunda ? (e.segunda === it.certo ? ' (acertei na segunda tentativa)' : ` (errei também na segunda: ${(opcoesDe(s, it).find(x => x[0] === e.segunda) || [])[1] || ''})`) : ''}`; };
    const L = [];
    L.push('Universidade Pessoal — resumo para avaliação');
    L.push(`Unidade: ${p.codigo}${d.titulo ? ' — ' + d.titulo : ''}${p.titulo && p.titulo !== d.titulo ? ' (título didático: ' + p.titulo + ')' : ''}`);
    L.push(`Versão do percurso: ${p.estado === 'piloto' ? 'PILOTO ' : ''}${p.rotulo || 'v' + p.versao}${p.atualizado ? ' de ' + fd(p.atualizado) : ''}`);
    L.push(`Pergunta central: ${p.pergunta}`);
    L.push(`Data do resumo: ${fd(d.hoje || '')}`);
    if (p.estado === 'piloto') L.push('Atenção: registros de PILOTO, de teste. Não contam como registro acadêmico oficial nem para o percurso oficial.');
    L.push('');
    L.push(`Objetivos (meta definida antes da avaliação: ${p.metaDominio || 'D3'}; domínio só com tarefa inédita e evidência):`);
    (p.objetivos || []).forEach(o => {
      const h = (r.aval || {})[o.id] || [], a = h[h.length - 1];
      L.push(`- ${o.id.toUpperCase()} ${o.texto} — ${a ? `último registro ${a.nivel} em ${fd(a.data)}${a.independente ? ' (tarefa inédita, sem ajuda relevante)' : ''}` : 'NA (não avaliado)'}`);
    });
    L.push('');
    const ps = p.passos || [];
    L.push(`Atividades do percurso principal (${ps.filter(s => feito(r, s.id)).length} de ${ps.length} feitas):`);
    ps.forEach(s => L.push(`- [${feito(r, s.id) ? 'feita ' + fd(r.passos[s.id].feito) : adiado(r, s.id) ? 'PRÁTICA PENDENTE desde ' + fd(r.passos[s.id].adiado) : 'não feita'}] ${s.titulo}${(r.passos || {})[s.id] && r.passos[s.id].alternativa ? ` — atividade equivalente aceita pelo avaliador: ${r.passos[s.id].alternativa}` : ''}`));
    const extras = [].concat(p.aprofundamento || [], p.recuperacao || []).filter(s => feito(r, s.id));
    if (extras.length) { L.push('Aprofundamento e recuperação feitos:'); extras.forEach(s => L.push(`- ${s.titulo} (${s.camada})`)); }
    L.push('');
    L.push('Materiais (só os marcados como estudados contam como consultados):');
    const fontes = todosPassos(p).filter(s => s.tipo === 'fontes').flatMap(s => s.materiais || []).map(x => materialDe(x, cat));
    const prontas = fontes.filter(m => !m.pendente);
    const estudados = prontas.filter(m => ['Concluído', 'Em andamento'].includes(mat[m.ref] && mat[m.ref].status));
    estudados.forEach(m => L.push(`- ESTUDADO (${mat[m.ref].status}): ${m.titulo} — ${m.autoria}${m.ano ? ' (' + m.ano + ')' : ''}${m.trecho ? ' — trecho indicado: ' + m.trecho : ''}`));
    const naoEst = prontas.filter(m => !estudados.includes(m));
    if (naoEst.length) L.push(`- Não marcados como estudados: ${naoEst.map(m => m.titulo + (m.opcional ? ' (opcional)' : '')).join('; ')}`);
    if (!estudados.length) L.push('- Nenhum material externo marcado como estudado (se usou a alternativa interna, ela aparece nas fichas abaixo).');
    const pend = fontes.filter(m => m.pendente).length;
    if (pend) L.push(`- ${pend} material(is) aguardando curadoria (não estudados)`);
    L.push('');
    L.push('Respostas por etapa (a ORIGINAL fica preservada; as CORREÇÕES vêm depois, com data):');
    todosPassos(p).forEach(s => {
      const cs = camposDe(s).filter(c => resp(s, c) && resp(s, c).original);
      const temClass = s.tipo === 'classificar' && (s.itens || []).some(it => (r.escolhas || {})[`${s.id}:${it.id}`]);
      const toques = itensBloco(s).filter(it => (r.escolhas || {})[`${s.id}:${it.id}`]);
      if (!cs.length && !temClass && !toques.length) return;
      L.push(`## ${s.titulo}${s.tipo === 'laboratorio' ? ' (evidências do laboratório)' : ''}`);
      cs.forEach(c => {
        const x = resp(s, c);
        L.push(`${c.rotulo}`);
        L.push(`  Original (${fd(x.original.em)}): ${x.original.texto}`);
        (x.correcoes || []).forEach(k => L.push(`  Correção (${fd(k.em)}): ${k.texto}`));
      });
      if (temClass) {
        const its = s.itens || [], rs = its.filter(it => r.escolhas[`${s.id}:${it.id}`]);
        const certas = rs.filter(it => !errou(it, r.escolhas[`${s.id}:${it.id}`])).length;
        L.push(`Exercício: ${certas} de ${its.length} certas na primeira escolha${rs.length < its.length ? ` (${its.length - rs.length} sem resposta)` : ''}.`);
        rs.filter(it => errou(it, r.escolhas[`${s.id}:${it.id}`])).forEach(it => L.push(erroTxt(s, it)));
      }
      const palpites = toques.filter(it => it.palpite), perguntas = toques.filter(it => !it.palpite);
      palpites.forEach(it => L.push(`Palpite (sem certo nem errado): "${it.texto}" — ${rotuloEscolha(s, it, r)}`));
      if (perguntas.length) {
        const erradas = perguntas.filter(it => errou(it, r.escolhas[`${s.id}:${it.id}`]));
        L.push(`Perguntas de toque: ${perguntas.length - erradas.length} de ${perguntas.length} certas na primeira escolha.`);
        erradas.forEach(it => L.push(erroTxt(s, it)));
      }
    });
    L.push('');
    L.push('Evidências por objetivo (etapas ligadas a cada objetivo e o que foi registrado nelas):');
    (p.objetivos || []).forEach(o => {
      const ss = todosPassos(p).filter(s => (s.objetivos || []).includes(o.id) && (feito(r, s.id) || camposDe(s).some(c => resp(s, c) && resp(s, c).original)));
      L.push(`- ${o.id.toUpperCase()}: ${ss.length ? ss.map(s => `${s.titulo} (${camposDe(s).filter(c => resp(s, c) && resp(s, c).original).length} resposta(s)${feito(r, s.id) ? ', feita' : ''})`).join('; ') : 'nenhuma evidência registrada'}`);
    });
    const duvidas = todosPassos(p).flatMap(s => camposDe(s).filter(c => /duvida/.test(c.id)).map(c => resp(s, c))).filter(x => x && x.original);
    L.push('');
    L.push('Síntese e dúvidas:');
    const sint = (p.passos || []).find(s => s.id.endsWith('-sintese'));
    const sx = sint && (sint.campos || []).find(c => c.id === 'sintese') && resp(sint, { id: 'sintese' });
    L.push(`- Síntese: ${sx && sx.original ? atual(sx) : 'não registrada'}`);
    if (duvidas.length) duvidas.forEach(x => L.push(`- Dúvida: ${atual(x)}`)); else L.push('- Dúvida: nenhuma registrada');
    L.push('Ajudas recebidas (pistas, IA, pessoas, fontes):');
    if ((r.ajudas || []).length) r.ajudas.forEach(a => L.push(`- ${fd(a.em)} · ${a.origem}${a.passo ? ' · ' + a.passo : ''}: ${a.texto}`)); else L.push('- nenhuma registrada');
    if ((r.transferencia || []).length) { L.push('Transferência:'); r.transferencia.forEach(t => L.push(`- ${fd(t.data)} · ${t.nivel}: ${t.tarefa}${t.evidencia ? ' — ' + t.evidencia : ''}`)); }
    if ((r.revisoes || []).length) { L.push('Revisões feitas:'); r.revisoes.forEach(v => { L.push(`- ${fd(v.data)} · ${v.resultado === 'retida' ? 'retida' : 'não retida'} (marcado pelo estudante)${v.nota ? ' — ' + v.nota : ''}`); if (v.resposta) L.push(`  Tarefa: ${v.tarefa}`, ...(v.previsao ? [`  Previsão, antes do resultado: ${v.previsao}`] : []), `  Resposta sem consulta: ${v.resposta}`); }); }
    if ((r.devolutivas || []).length) { L.push('Devolutivas anteriores:'); r.devolutivas.forEach(v => L.push(`- ${fd(v.data)}: ${v.texto}`)); }
    L.push('');
    L.push('Critérios: NA e D0–D5 por objetivo; D3 exige explicar, justificar e aplicar em situação inédita, sem ajuda relevante; um objetivo não compensa outro. Etapas feitas, tempo e acertos não são domínio.');
    const crit = (p.objetivos || []).filter(o => o.criterio);
    if (crit.length) {
      L.push(`O que conta como ${p.metaDominio || 'D3'} em cada objetivo (proposta em teste; faltou algo ou houve erro crítico, ainda não chegou lá):`);
      crit.forEach(o => L.push(`- ${o.id.toUpperCase()}: ${o.criterio}`, `  Erro crítico: ${o.critico}`, `  Ao avaliar: ${o.aplicar}`));
    }
    L.push('Peço avaliação de cada objetivo com uma situação inédita, sem gabarito; aguarde minha resposta antes da correção.');
    L.push(`Pronto, estudei. ${p.codigo}.`);
    return L.join('\n');
  }

  const rotuloEscolha = (s, it, r) => { const e = (r.escolhas || {})[`${s.id}:${it.id}`]; return e ? (opcoesDe(s, it).find(x => x[0] === e.primeira) || [])[1] || '' : ''; };

  // ---------------------------------------------------------------- interface
  function criar(ctx) {
    const { S, esc } = ctx;
    const LISTA = (g.UP_PERCURSOS || []).filter(p => { const er = validar(p, ctx.opcoesValidacao); if (er.length && g.console) console.error('Percurso inválido; fica fora da trilha', er); return !er.length; })
      .sort((a, b) => a.codigo.localeCompare(b.codigo));
    const porCod = cod => LISTA.find(p => p.codigo === cod) || null;
    const fdh = iso => { if (!iso) return ''; const dt = new Date(iso); return isNaN(dt) ? ctx.fmtDate(String(iso).slice(0, 10)) : dt.toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }); };
    const novoId = pre => pre + '-' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
    const passoDe = (p, id) => todosPassos(p).find(s => s.id === id) || null;
    const ROT_ESTADO = { concluida: ['Concluída', 'es-b4'], disponivel: ['Disponível', 'pc-disp'], pendente: ['Bloqueada', 'pc-pend-b'], adiada: ['Prática pendente', 'es-b3'] };
    const estadoChip = e => { const x = ROT_ESTADO[e] || ROT_ESTADO.pendente; return `<span class="es-badge ${x[1]}">${x[0]}</span>`; };
    const objetivoTxt = (p, id) => ((p.objetivos || []).find(o => o.id === id) || {}).texto || id;
    if (typeof S.pcUn !== 'string') S.pcUn = '';
    if (typeof S.pcPasso !== 'string') S.pcPasso = '';
    if (S.pcUn && !porCod(S.pcUn) && !ctx.unidadeDoc(S.pcUn)) S.pcUn = '';
    // Unidade ativa (em estudo): guardada em S.trilhaAtiva; começa na unidade inicial e só avança no percurso oficial.
    const ativa = () => { const a = ctx.unidadeAtiva(); return porCod(a) || ctx.unidadeDoc(a) ? a : (LISTA[0] ? LISTA[0].codigo : ''); };
    const unAtual = () => (S.pcUn && (porCod(S.pcUn) || ctx.unidadeDoc(S.pcUn))) ? S.pcUn : ativa();

    // O diagnóstico do módulo (app/diagnostico.js) vem antes da primeira etapa.
    const diagPendente = p => !!(p && ctx.diagPendente && ctx.diagPendente(p));
    // 24/12/2026: com mais de uma unidade no módulo, a seguinte abre quando a anterior termina (prática pendente não trava).
    // A unidade em estudo e as de antes dela nunca ficam travadas. Devolve o código da unidade que falta, ou ''.
    const terminou = p => { const r = leRegistro(S, p); return (p.passos || []).every(s => feito(r, s.id) || adiado(r, s.id)); };
    function unidadeQueFalta(p) {
      if (!p || p.codigo <= ativa()) return '';
      const antes = LISTA.filter(x => x.codigo.slice(0, 3) === p.codigo.slice(0, 3) && x.codigo < p.codigo && x.codigo >= ativa());
      const falta = antes.find(x => !terminou(x));
      return falta ? falta.codigo : '';
    }
    const bloq = (p, r, s) => { const u = unidadeQueFalta(p); return u ? `unidade ${u}` : s && s.camada !== 'recuperacao' && diagPendente(p) ? 'Diagnóstico do módulo' : bloqueio(p, r, s); };
    function abrirContinuar() {
      const c = continuar(); S.tab = 'percurso'; S.pcUn = c.cod; S.pcPasso = '';
      if (diagPendente(porCod(c.cod))) { ctx.abrirDiag(c.cod.slice(0, 3)); return; }
      S.pcPasso = c.passo; ctx.save(); ctx.render(); g.scrollTo && g.scrollTo(0, 0);
    }
    function continuar() {
      let cod = ativa(), p = porCod(cod);
      if (!p) return { cod, passo: '' };
      // Piloto terminado: a trilha mostra a unidade seguinte, sem mudar a unidade ativa (que só avança no percurso oficial).
      if (p.estado === 'piloto' && terminou(p)) {
        const seg = LISTA.find(x => x.codigo > cod && x.codigo.slice(0, 3) === cod.slice(0, 3) && !terminou(x));
        if (seg) { p = seg; cod = seg.codigo; }
      }
      const r = leRegistro(S, p), prox = proximoPasso(p, r);
      return { cod, passo: prox ? prox.id : '' };
    }

    // ---- campos com original + correções
    function viewCampo(p, s, c) {
      const reg = leRegistro(S, p), k = `${s.id}:${c.id}`, x = reg.respostas[k], idc = `pc-c-${s.id}-${c.id}`, opc = c.opcional ? ' <small class="es-muted">(opcional)</small>' : '';
      // Rascunho salvo sozinho enquanto o estudante escreve; vira "original" só ao tocar em Guardar.
      const ras = (reg.rascunhos || {})[k];
      if (!x || !x.original) return `<div class="pc-campo"><label class="es-label" for="${esc(idc)}">${esc(c.rotulo)}${opc}</label>
        ${c.inicio ? `<p class="es-text pc-inicio" id="${esc(idc)}-i">${esc(c.inicio)}…</p>` : ''}
        <textarea class="es-input" rows="3" id="${esc(idc)}"${c.inicio ? ` aria-describedby="${esc(idc)}-i" placeholder="continue a frase"` : ''} data-es="pc-rascunho" data-v="${esc(k)}">${ras && ras.texto ? esc(ras.texto) : ''}</textarea>
        <div class="es-row"><button class="es-btn es-primary es-sm" data-es="pc-guardar" data-v="${esc(k)}">Confirmar resposta</button><small class="es-muted pc-rasc" aria-live="polite">${ras && ras.texto ? 'Rascunho salvo automaticamente.' : 'O rascunho é salvo automaticamente.'}</small></div></div>`;
      const cs = Array.isArray(x.correcoes) ? x.correcoes : [], ult = cs[cs.length - 1];
      return `<div class="pc-campo"><b class="pc-rot">${esc(c.rotulo)}</b>${opc}
        <div class="pc-orig"><small>Resposta original · ${esc(fdh(x.original.em))}</small><span>${esc(x.original.texto)}</span></div>
        ${cs.length ? `<details class="es-details"><summary>Correções (${cs.length})</summary><ul class="es-links">${cs.map(k2 => `<li><span>${esc(fdh(k2.em))} — ${esc(k2.texto)}</span></li>`).join('')}</ul></details>` : ''}
        ${c.exemplo ? `<details class="es-details pc-exemplo"><summary>Comparar com um exemplo</summary><p class="es-text">${esc(c.exemplo)}</p><p class="es-muted">É só um jeito possível. O seu pode ser diferente e estar certo.</p></details>` : ''}
        <details class="es-details"><summary>Corrigir ou completar</summary><p class="es-muted">A resposta original continua guardada.</p>
          <textarea class="es-input" rows="3" id="${esc(idc)}">${esc(ult ? ult.texto : x.original.texto)}</textarea>
          <button class="es-btn es-ghost es-sm" data-es="pc-corrigir" data-v="${esc(k)}">Guardar correção</button></details></div>`;
    }
    function viewAjudas(p, s) {
      const l = leRegistro(S, p).ajudas.filter(a => a.passo === s.id);
      return `<details class="es-details pc-ajuda"><summary>Recebi ajuda${l.length ? ` (${l.length})` : ''}</summary>
        <p class="es-muted">Registre ajudas à parte (IA, pessoa, livro). Elas não apagam nem mudam a resposta original.</p>
        ${l.length ? `<ul class="es-links">${l.map(a => `<li><span>${esc(fdh(a.em))} · ${esc(a.origem)} — ${esc(a.texto)}</span></li>`).join('')}</ul>` : ''}
        <select class="es-input" id="pc-aj-o-${esc(s.id)}" aria-label="Origem da ajuda">${ORIGENS_AJUDA.map(x => `<option>${esc(x)}</option>`).join('')}</select>
        <textarea class="es-input" rows="2" id="pc-aj-t-${esc(s.id)}" placeholder="Que ajuda foi e o que ela mudou" aria-label="Ajuda recebida"></textarea>
        <button class="es-btn es-ghost es-sm" data-es="pc-ajuda" data-v="${esc(s.id)}">Registrar ajuda</button></details>`;
    }
    function viewFicha(p, s) {
      const linha = (n, v) => `<div><dt>${n}</dt><dd>${esc(v)}</dd></div>`;
      return `<dl class="pc-ficha">${linha('Objetivo', s.objetivo)}${linha('Duração', s.duracao + ' min')}${linha('Recurso', s.recurso)}${linha('Ferramenta', s.ferramenta)}${linha('Evidência', s.evidencia)}
        ${(s.objetivos || []).length ? linha('Objetivos da unidade', s.objetivos.map(o => objetivoTxt(p, o)).join(' · ')) : ''}</dl>`;
    }
    // Uma pergunta de toque: a primeira escolha fica guardada e o retorno aparece na hora (ou no fim, se a etapa pedir).
    // Errou com 3 opções ou mais: tenta mais uma vez antes de ver a explicação.
    function viewItem(s, r, it, opcoes, mostra, travado) {
      const e = r.escolhas[`${s.id}:${it.id}`], outra = mostra && podeTentar(s, it, e), fim = e && !outra;
      const marca = v => !e ? '' : !mostra || it.palpite ? (v === e.primeira ? ' pc-escolhida' : '') : v === it.certo && fim ? ' pc-certa' : v === e.primeira || v === e.segunda ? ' pc-errada' : '';
      const ok = e && (!errou(it, e) || e.segunda === it.certo);
      const volta = !e ? '' : !mostra ? '<p class="es-muted">Escolha guardada. O retorno aparece depois da última frase.</p>'
        : outra ? `<p class="es-text pc-volta pc-volta-nao">Ainda não é essa. ${it.dica ? 'Pista: ' + esc(it.dica) : 'Compare as outras opções.'} Tente mais uma vez.</p>`
          : it.palpite ? `<p class="es-text pc-volta">${esc(it.exp)}</p>`
            : `<p class="es-text pc-volta ${ok ? 'pc-volta-ok' : 'pc-volta-nao'}">${ok ? '<span aria-hidden="true">✓ </span><span class="up-so-leitor">Certo. </span>' : '<span class="up-so-leitor">Não foi dessa vez. </span>'}${esc(it.exp || '')}</p>`;
      return `<div class="pc-item"><p class="es-text">${esc(it.texto)}</p><div class="es-row">${opcoes.map(([v, l]) =>
        `<button class="es-btn es-ghost es-sm${marca(v)}" data-es="pc-escolher" data-v="${esc(s.id + ':' + it.id)}" data-o="${esc(v)}" ${travado || fim || (e && (v === e.primeira || !mostra)) ? 'disabled' : ''} aria-pressed="${e && (v === e.primeira || v === e.segunda) ? 'true' : 'false'}">${esc(l)}</button>`).join('')}</div>
        <div role="status">${volta}</div></div>`;
    }
    function viewClassificar(p, s) {
      // "depois": frase com opções próprias, que só aparece quando as primeiras já foram respondidas.
      const r = leRegistro(S, p), its = s.itens || [], base = its.filter(it => !it.depois), extra = its.filter(it => it.depois);
      const todas = base.every(it => r.escolhas[`${s.id}:${it.id}`]), tudo = todas && extra.every(it => itemPronto(r, s, it));
      // Com "retornoAoFinal", o retorno só aparece depois das seis respostas; com campos, as justificativas vêm antes.
      const mostra = !s.retornoAoFinal || todas;
      const travado = (s.campos || []).some(c => !c.opcional && !(r.respostas[`${s.id}:${c.id}`] || {}).original);
      return `${(s.campos || []).map(c => viewCampo(p, s, c)).join('')}
        ${travado ? '<p class="es-muted pc-aviso">Guarde suas justificativas para liberar as escolhas.</p>' : ''}
        <div class="pc-class">${base.map(it => viewItem(s, r, it, opcoesDe(s, it), mostra, travado)).join('')}</div>
        ${todas && extra.length ? `<div class="pc-class pc-toque pc-extra">${extra.map(it => viewItem(s, r, it, opcoesDe(s, it), true, false)).join('')}</div>` : ''}
        ${tudo && s.depois ? `<p class="es-text pc-depois">${esc(s.depois)}</p>` : ''}${tudo ? (s.camposDepois || []).map(c => viewCampo(p, s, c)).join('') : ''}`;
    }
    // Blocos progressivos: abre um por vez; o próximo só aparece depois de responder a pergunta do bloco atual.
    const figura = x => x.figura && g.UPFiguras ? g.UPFiguras.html(x.figura) : '';
    const naUltimaParte = (s, r) => !(s.blocos || []).length || (+(r.blocos || {})[s.id] || 0) >= s.blocos.length - 1;
    function viewBlocos(p, s) {
      const r = leRegistro(S, p), bl = s.blocos || [], n = Math.min(Math.max(0, +(r.blocos || {})[s.id] || 0), bl.length - 1);
      const pronto = b => (b.campos || []).filter(c => !c.opcional).every(c => (r.respostas[`${s.id}:${c.id}`] || {}).original) && (b.itens || []).every(it => itemPronto(r, s, it));
      return `<div class="pc-blocos"><p class="es-muted">Parte ${n + 1} de ${bl.length}</p>${bl.slice(0, n + 1).map((b, i) => `<section class="pc-bloco-aula${i < n ? ' pc-bloco-lido' : ''}" aria-label="${esc(b.titulo)}">
          ${i < n ? `<details class="es-details"><summary>${esc(b.titulo)} · lido</summary>` : `<h3 class="es-h3">${esc(b.titulo)}</h3>`}
          ${b.texto.map(x => `<p class="es-text">${marcar(esc, x, p.termos)}</p>`).join('')}
          ${figura(b)}
          ${(b.retornoDepois ? [] : b.textoDepois || []).map(x => `<p class="es-text">${marcar(esc, x, p.termos)}</p>`).join('')}
          ${(b.itens || []).length ? `<div class="pc-class pc-toque">${b.itens.map(it => viewItem(s, r, it, it.opcoes, true, false)).join('')}</div>` : ''}
          ${(b.retornoDepois && pronto(b) ? b.textoDepois || [] : []).map(x => `<p class="es-text">${marcar(esc, x, p.termos)}</p>`).join('')}
          ${b.contraste && pronto(b) ? `<div class="pc-contraste"><p class="es-text"><b><span aria-hidden="true">✓ </span>É ${esc(b.contraste.ideia)}:</b> ${esc(b.contraste.sim)}</p><p class="es-text"><b><span aria-hidden="true">✗ </span>Não é:</b> ${esc(b.contraste.nao)}</p><p class="es-muted">${esc(b.contraste.porque)}</p></div>` : ''}
          ${(b.campos || []).map(c => viewCampo(p, s, c)).join('')}${i < n ? '</details>' : ''}</section>`).join('')}
        ${n < bl.length - 1 ? (pronto(bl[n]) ? `<button class="es-btn es-primary es-full" data-es="pc-bloco" data-v="${esc(s.id)}">Continuar: ${esc(bl[n + 1].titulo)}</button>` : '<p class="es-muted">Responda para abrir a próxima parte.</p>') : (s.campos || []).length ? '<p class="es-muted">Última parte. Falta só a pergunta final.</p>' : ''}</div>`;
    }
    // Antes da última parte da aula aparece só o que é marcado "sempre" (as palavras da unidade); o resto vem no fim.
    function viewConsulta(p, s, tudo) {
      const lista = (s.consulta || []).filter(c => tudo || c.sempre);
      if (!lista.length) return '';
      return `<div class="pc-bloco pc-consulta"><b>Para consultar</b><p class="es-muted">Funciona sem internet.</p>${lista.map(c => `<details class="es-details"><summary>${esc(c.titulo)}</summary>
        ${(c.fluxo || []).length ? `<ul class="pc-fluxo">${c.fluxo.map(([a, b]) => `<li><span>${esc(a)}</span> <b aria-label="leva a">→</b> <span>${esc(b)}</span></li>`).join('')}</ul>` : ''}
        ${(c.texto || []).map(x => `<p class="es-text">${marcar(esc, x, p.termos)}</p>`).join('')}
        ${c.tabela ? `<div class="pc-tab-wrap"><table class="pc-tab"><thead><tr>${c.tabela.cab.map(h => `<th scope="col">${esc(h)}</th>`).join('')}</tr></thead><tbody>${c.tabela.linhas.map(l => `<tr>${l.map((x, i) => `<td data-rot="${esc(c.tabela.cab[i])}">${esc(x)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>` : ''}</details>`).join('')}</div>`;
    }
    // Pistas graduais do próprio app (texto fixo, sem IA). Cada pista aberta vira uma ajuda registrada.
    function viewPistas(p, s) {
      if (s.tipo === 'avaliacao' || !(s.pistas || []).length) return '';
      const n = Math.min(+(leRegistro(S, p).pistas || {})[s.id] || 0, s.pistas.length);
      return `<div class="pc-bloco pc-pistas"><b>Precisa de uma dica?</b><p class="es-muted">Tente primeiro. Cada dica aberta fica anotada como ajuda.</p>
        ${n ? `<ol class="es-ol">${s.pistas.slice(0, n).map(x => `<li>${esc(x)}</li>`).join('')}</ol>` : ''}
        ${n < s.pistas.length ? `<button class="es-btn es-ghost es-sm" data-es="pc-pista" data-v="${esc(s.id)}">Ver dica ${n + 1} de ${s.pistas.length}</button>` : '<p class="es-muted">Não há mais dicas. Se ainda estiver difícil, use os reforços da trilha.</p>'}</div>`;
    }
    // Pedido de tutoria para o Q (modo IA, quando o estudante o configurou). O texto vai para a área de transferência;
    // o Q mostra o que será enviado antes de enviar. Nenhuma resposta ou registro do estudante entra sozinho.
    function pedidoQ(p, s) {
      return ['Você é um tutor da Universidade Pessoal. Regras: não dê a resposta pronta; faça UMA pergunta orientadora por vez e espere;',
        'se eu pedir, dê uma pista conceitual curta; não reescreva minha resposta; aponte onde misturei descrição e explicação, se for o caso.',
        `Unidade ${p.codigo} — ${p.pergunta}`, `Etapa: ${s.titulo}. ${s.instrucao}`,
        `Objetivos da etapa: ${(s.objetivos || []).map(o => o.toUpperCase()).join(', ')}.`, 'Minha tentativa: (cole ou escreva aqui o que você quiser mostrar)'].join('\n');
    }
    // Passada de uso no celular (22/12/2026): acesso, verificação, extensão conferida e pendências ficam em "Sobre a fonte",
    // recolhido, para o cartão não passar de várias telas. Minutos e trecho indicado continuam à vista.
    function viewMaterial(m, i) {
      const f = faltasMaterial(m), st = (S.mat[m.ref] && S.mat[m.ref].status) || 'Quero ver';
      if (m.pendente) return `<div class="pc-mat pc-pend"><span class="es-badge">Pendente</span><b>${esc(m.funcao)}</b>
        <small>Aguardando fonte verificada da pesquisa (formatos aceitos: ${esc((m.tipos.length ? m.tipos : TIPOS_MATERIAL).join(', '))}). Não pode ser marcado como concluído.</small></div>`;
      return `<div class="pc-mat${m.opcional ? ' pc-mat-opc' : ''}"><div class="es-row es-between"><span><span class="es-tag">${esc(m.tipo || 'Material')}</span>${m.opcional ? ' <span class="es-tag">Opcional</span>' : ''}${m.link ? ' <span class="es-tag pc-net" title="Abre um site externo">Precisa de internet</span>' : ''}</span><span class="es-badge">${esc(st)}</span></div>
        <b>${esc(m.titulo)}</b><small>${esc(m.autoria)}${m.ano ? ' · ' + esc(m.ano) : ''}${m.idioma ? ' · ' + esc(m.idioma) : ''}</small>
        <p class="es-text">${esc(m.funcao)}</p>
        <dl class="pc-ficha">${m.paginas ? `<div><dt>Páginas</dt><dd>${esc(m.paginas)}</dd></div>` : ''}${m.minutos ? `<div><dt>Minutos</dt><dd>${esc(m.minutos)}</dd></div>` : ''}
          ${m.trecho ? `<div><dt>Trecho indicado</dt><dd>${esc(m.trecho)}</dd></div>` : ''}</dl>
        ${m.aviso ? `<p class="es-text pc-aviso">${esc(m.aviso)}</p>` : ''}
        <details class="es-details pc-sobre-fonte"><summary>Sobre a fonte${m.pendencias.length ? ' (tem pendência)' : ''}</summary><dl class="pc-ficha">
          <div><dt>Acesso</dt><dd>${esc(m.acesso || '—')}</dd></div><div><dt>Verificação</dt><dd>${esc(m.verificacao || '—')} ${esc(ctx.VERIF[m.verificacao] || '')}</dd></div>
          <div><dt>Extensão conferida pela auditoria</dt><dd>${esc(m.extensao || '—')}</dd></div></dl>
          ${m.pendencias.length ? `<p class="es-muted">Pendente: ${esc(m.pendencias.join(' '))}</p>` : ''}</details>
        ${m.roteiro ? `<ol class="es-ol pc-roteiro"><li><b>Antes:</b> ${esc(m.roteiro.antes)}</li><li><b>Durante:</b> ${esc(m.roteiro.durante)}</li><li><b>Depois:</b> ${esc(m.roteiro.depois)}</li></ol>` : ''}
        ${m.alternativaManual ? `<details class="es-details"><summary>Alternativa sem internet</summary><p class="es-text">${esc(m.alternativaManual)}</p></details>` : ''}
        <div class="es-row">${m.link ? `<a class="es-btn es-primary es-sm" href="${esc(m.link)}" target="_blank" rel="noopener">Abrir</a>` : ''}
          ${f.length ? `<small class="es-muted">Falta: ${esc(f.join(', '))}</small>` : `<button class="es-btn es-ghost es-sm" data-es="pc-mat" data-id="${esc(m.ref)}" data-v="Em andamento">Estudando</button><button class="es-btn es-ghost es-sm" data-es="pc-mat" data-id="${esc(m.ref)}" data-v="Concluído">Concluído</button>`}</div></div>`;
    }
    function viewAvaliacao(p) {
      const cod = p.codigo, r = leRegistro(S, p), doc = ctx.unidadeDoc(cod), txt = resumo(p);
      const prox = ctx.proximaUnidade(cod);
      return `<div class="pc-bloco"><button class="es-btn es-primary es-full" data-es="pc-copiar">Copiar resumo para avaliação</button>
        <p class="es-muted">Depois, volte ao ChatGPT e escreva <b>Pronto, estudei</b>. O resumo não leva chaves, senhas nem configurações.</p>
        <details class="es-details"><summary>Ver o texto do resumo</summary><textarea class="es-input pc-resumo" rows="10" readonly aria-label="Resumo para avaliação">${esc(txt)}</textarea></details></div>
        <div class="pc-bloco"><h3 class="es-h3">Devolutiva da avaliação</h3>
        ${r.devolutivas.length ? `<ul class="es-links">${r.devolutivas.map(v => `<li><span>${esc(ctx.fmtDate(v.data))} — ${esc(v.texto)}</span></li>`).join('')}</ul>` : '<p class="es-muted">Nenhuma devolutiva registrada ainda.</p>'}
        <input class="es-input" type="date" id="pc-dv-d" value="${ctx.today()}" aria-label="Data da devolutiva">
        <textarea class="es-input" rows="3" id="pc-dv-t" placeholder="Resultado por objetivo, o que retomar e próxima revisão" aria-label="Devolutiva"></textarea>
        <button class="es-btn es-ghost es-full" data-es="pc-devolutiva">Registrar devolutiva</button>
        ${prox && p.estado === 'piloto' ? `<p class="es-muted">Piloto: a unidade ativa não avança com registros de teste. Ela avança no percurso oficial, depois da devolutiva.</p>` : ''}
        ${prox && p.estado !== 'piloto' ? `<p class="es-muted">${r.devolutivas.length ? 'Devolutiva registrada.' : 'Registre a devolutiva antes de seguir (recomendado).'}</p>
          <button class="es-btn ${r.devolutivas.length ? 'es-primary' : 'es-ghost'} es-full" data-es="pc-seguir" data-v="${esc(prox)}">Seguir para ${esc(prox)}</button>` : ''}</div>
        <p class="es-muted">${esc(doc ? doc.titulo : '')}: domínio, retenção e transferência ficam em Acompanhamento, na trilha.</p>`;
    }
    // O que eu pensava, o que observei: respostas de etapas anteriores, para comparar com o que se conclui agora.
    function viewRelembrar(p, s, r) {
      if (!(s.relembrar || []).length) return '';
      return `<div class="pc-bloco pc-relembrar"><b>Antes de escrever, compare</b><dl class="pc-ficha">${s.relembrar.map(x => {
        const [sid, cid] = x.de.split(':'), sx = passoDe(p, sid), it = sx && itensDe(sx).find(k => k.id === cid), rr = r.respostas[x.de];
        const t = it ? rotuloEscolha(sx, it, r) : rr && rr.original ? rr.original.texto : '';
        return `<div><dt>${esc(x.rotulo)}</dt><dd>${esc(t || (adiado(r, sid) ? 'Prática pendente: ainda sem registro. Você pode usar o caso da aula e dizer que os dados são do exemplo.' : 'Sem registro.'))}</dd></div>`; }).join('')}</dl></div>`;
    }
    // Uma pergunta curta conforme o diagnóstico: com 1 acerto, outro exemplo; com 2, um desafio. Não trava nada.
    function viewSondagem(p, r) {
      const d = p.sondagem && ctx.diagUnidade ? ctx.diagUnidade(p.codigo) : null; if (!d || !d.certas) return '';
      const k = d.certas >= d.total && !d.inseguro ? 'dois' : 'um', it = Object.assign({ id: k }, p.sondagem[k]);
      return `<div class="es-card pc-sondagem"><b>${k === 'dois' ? 'Um desafio antes de começar' : 'Mais um exemplo antes de começar'}</b><p class="es-muted">Opcional. Você pode pular.</p><div class="pc-toque">${viewItem({ id: SONDA }, r, it, it.opcoes, true, false)}</div></div>`;
    }
    // Sem copo, lápis ou régua: segue o estudo e a prática fica pendente (nunca vira "feita" sozinha).
    function viewAdiar(s, r) {
      if (!s.adiavel || feito(r, s.id)) return '';
      return adiado(r, s.id) ? `<div class="pc-bloco pc-adiada"><b>Prática pendente</b><p class="es-text">Você pode seguir estudando. Quando tiver os materiais, volte aqui e faça a experiência.</p>
          <details class="es-details"><summary>O professor aceitou outra atividade no lugar</summary><textarea class="es-input" rows="2" id="pc-alt-${esc(s.id)}" aria-label="Que atividade foi aceita"></textarea>
          <button class="es-btn es-ghost es-sm" data-es="pc-alternativa" data-v="${esc(s.id)}">Registrar atividade aceita</button></details></div>`
        : `<div class="pc-bloco"><button class="es-btn es-ghost es-full" data-es="pc-adiar" data-v="${esc(s.id)}">Estou sem os materiais. Continuar e fazer depois</button></div>`;
    }
    function viewPasso(p, s) {
      const cod = p.codigo, r = leRegistro(S, p), todos = p.passos || [], i = todos.findIndex(x => x.id === s.id);
      const cartoes = (s.materiais || []).map(x => viewMaterial(materialDe(x, ctx.catalogo()))).join('');
      const mats = !cartoes ? '' : (s.materiais || []).every(m => m.opcional) ? `<details class="es-details pc-opcionais"><summary>Quer ir além? ${s.materiais.length} materiais opcionais</summary><div class="pc-mats">${cartoes}</div></details>` : `<div class="pc-mats">${cartoes}</div>`;
      const pm = Number.isInteger(s.posicaoMateriais) ? s.posicaoMateriais : 1;
      const corpo = s.tipo === 'classificar' ? viewClassificar(p, s)
        : s.tipo === 'avaliacao' ? viewAvaliacao(p)
        : (s.tipo === 'fontes' ? figura(s) + (s.campos || []).slice(0, pm).map(c => viewCampo(p, s, c)).join('') + mats + (s.campos || []).slice(pm).map(c => viewCampo(p, s, c)).join('')
          : ((s.blocos || []).length ? viewBlocos(p, s) : '') + (naUltimaParte(s, r) ? (s.campos || []).map(c => viewCampo(p, s, c)).join('') : ''));
      const lab = s.tipo === 'laboratorio';
      const respondeuTudo = obrigatorios(s).every(c => (r.respostas[`${s.id}:${c.id}`] || {}).original);
      const nConc = todos.filter(x => feito(r, x.id)).length, est = s.camada === 'principal' ? (estadosEtapas(p, r).find(x => x.id === s.id) || {}).estado : (feito(r, s.id) ? 'concluida' : 'disponivel');
      const posTxt = s.camada === 'principal' ? `Etapa ${i + 1} de ${todos.length}` : s.camada === 'aprofundamento' ? 'Aprofundamento (opcional)' : 'Recuperação';
      return `<div class="tl-barra"><button class="tl-x" data-es="pc-voltar" aria-label="Voltar à trilha">←</button>
          <div class="tl-prog" role="progressbar" aria-label="Etapas concluídas" aria-valuemin="0" aria-valuemax="${todos.length}" aria-valuenow="${nConc}"><i style="width:${todos.length ? Math.round(nConc / todos.length * 100) : 0}%"></i></div>
          <small class="pc-conc">${nConc} de ${todos.length} concluídas</small></div>
        <div class="es-card pc-passo" data-passo="${esc(s.id)}"><div class="es-row es-between"><span class="es-tag pc-pos">${esc(posTxt)}</span>${estadoChip(est)}</div>
          <small class="es-muted">${esc(cod)}${p.estado === 'piloto' ? ' · piloto' : ''}</small>
          <h2 class="es-h3">${esc(s.titulo)}</h2>
          ${s.provisorio ? '<p class="es-muted pc-aviso">Texto provisório do piloto: será substituído depois da curadoria.</p>' : ''}
          <p class="es-text pc-instr">${esc(s.instrucao)}</p>
          ${lab && s.semIA ? `<p class="es-text pc-semia">${esc(s.semIA)}</p>` : ''}
          ${(s.pontos || []).length ? `<ol class="es-ol">${s.pontos.map(t => `<li>${marcar(esc, t)}</li>`).join('')}</ol>` : ''}
          <details class="es-details"><summary>Sobre esta etapa</summary>${viewFicha(p, s)}</details></div>
        ${i === 0 && !feito(r, s.id) ? viewSondagem(p, r) : ''}
        <div class="es-card">${viewRelembrar(p, s, r)}${corpo}
          ${lab ? viewAdiar(s, r) : ''}
          ${lab && s.modelo ? (respondeuTudo ? `<details class="es-details"><summary>Conferir com uma resposta-modelo</summary><p class="es-text">${esc(s.modelo)}</p><p class="es-muted">Compare e registre a revisão em "Corrigir ou completar". A original fica guardada.</p></details>` : '<p class="es-muted">A resposta-modelo aparece depois que você guardar todas as partes.</p>') : ''}
          ${s.debate ? `<div class="pc-bloco"><b>Debate opcional com o QUANTUM</b><p class="es-muted">Peça ao QUANTUM uma objeção à sua síntese e registre o que mudou em "Recebi ajuda". Sem IA, escreva você mesmo a melhor objeção no campo de debate.</p>${ctx.temQ() ? '<button class="es-btn es-ghost es-sm" data-es="pc-q">Abrir o QUANTUM</button>' : '<p class="es-muted">O QUANTUM não está disponível neste aparelho agora.</p>'}</div>` : ''}
          ${viewConsulta(p, s, naUltimaParte(s, r) || !itensBloco(s).length)}
          ${viewPistas(p, s)}
          ${s.tipo !== 'avaliacao' && (s.pistas || []).length && ctx.temQ() ? `<details class="es-details pc-tutor"><summary>Preciso de mais ajuda (QUANTUM)</summary>
            <p class="es-muted">Copia um pedido de tutoria (uma pergunta por vez, sem resposta pronta) e abre o QUANTUM. Você escolhe o que colar da sua tentativa; ele mostra tudo antes de enviar. Depois registre a ajuda em "Recebi ajuda".</p>
            <button class="es-btn es-ghost es-sm" data-es="pc-pedido-q" data-v="${esc(s.id)}">Copiar pedido e abrir o QUANTUM</button></details>` : ''}
          ${s.tipo === 'avaliacao' ? '<p class="es-muted pc-aviso">Avaliação independente: aqui não há pistas nem tutoria. Responda ao professor só com suas palavras; se receber ajuda, registre-a.</p>' : ''}
          ${s.tipo !== 'avaliacao' && !(s.pistas || []).length && ctx.temQ() ? '<button class="es-btn es-ghost es-sm" data-es="pc-q">Preciso de ajuda</button>' : ''}
          ${s.tipo !== 'avaliacao' ? viewAjudas(p, s) : ''}</div>
        <div class="es-row pc-acoes">${feito(r, s.id) ? `<button class="es-btn es-ghost" data-es="pc-desfeito" data-v="${esc(s.id)}">Desmarcar</button>` : !naUltimaParte(s, r) ? '' : `<button class="es-btn es-primary" data-es="pc-feito" data-v="${esc(s.id)}">Concluir etapa</button>`}
          <button class="es-btn es-ghost" data-es="pc-voltar">Voltar à trilha</button></div>`;
    }
    function viewAcompanhamento(p) {
      const cod = p.codigo, r = leRegistro(S, p), un = r, piloto = p.estado === 'piloto', antigos = registrosPiloto(S, p);
      const iv = intervalosValidos(r.intervalos) ? r.intervalos : INTERVALOS_PADRAO, ps = p.passos || [], nf = ps.filter(s => feito(r, s.id)).length;
      const objs = (p.objetivos || []).map(o => {
        const h = (r.aval || {})[o.id] || [], a = h[h.length - 1], meta = o.meta || p.metaDominio || 'D3';
        return `<div class="es-vt"><div class="es-row es-between"><b>${esc(o.texto)}</b><span class="es-badge ${a ? (a.erroCritico ? 'es-b1' : ctx.nivelRank(a.nivel) >= ctx.nivelRank(meta) ? 'es-b4' : 'es-b3') : ''}">${a ? esc(a.nivel) : 'NA'}</span></div>
          <small>Meta ${esc(meta)}${a ? ` · ${esc(ctx.fmtDate(a.data))} · ${esc(a.modalidade)}${a.independente ? ' · tarefa inédita, sem ajuda' : ''}` : ' · sem avaliação registrada'}</small>
          ${h.length ? `<details class="es-details"><summary>Histórico (${h.length})</summary><ul class="es-links">${h.map(x => `<li><span>${esc(ctx.fmtDate(x.data))} · <b>${esc(x.nivel)}</b> · ${esc(x.modalidade)}${x.evidencia ? ' — ' + esc(x.evidencia) : ''}</span></li>`).join('')}</ul></details>` : ''}
          <details class="es-details"><summary>Registrar avaliação</summary>
            <select class="es-input" id="pc-av-n-${esc(o.id)}" aria-label="Nível">${ctx.NIVEIS.map(([c, n]) => `<option value="${c}">${c} — ${n}</option>`).join('')}</select>
            <select class="es-input" id="pc-av-m-${esc(o.id)}" aria-label="Modalidade">${['Diagnóstica', 'Formativa', 'Domínio'].map(x => `<option>${x}</option>`).join('')}</select>
            <input class="es-input" type="date" id="pc-av-d-${esc(o.id)}" value="${ctx.today()}" aria-label="Data real">
            <textarea class="es-input" rows="2" id="pc-av-e-${esc(o.id)}" placeholder="Evidência: tarefa, resposta, correção e ajuda" aria-label="Evidência"></textarea>
            <label class="es-check"><input type="checkbox" id="pc-av-i-${esc(o.id)}"> Tarefa inédita, feita sem ajuda relevante</label>
            <label class="es-check"><input type="checkbox" id="pc-av-c-${esc(o.id)}"> Houve erro crítico</label>
            <button class="es-btn es-primary es-full" data-es="pc-avaliar" data-v="${esc(o.id)}" data-u="${esc(cod)}">Registrar</button></details></div>`;
      }).join('');
      const tarefaRev = tarefaDaRevisao(p, un), prev = tarefaRev && tarefaRev.depois ? previsaoDe(un) : null, primeira = !!tarefaRev && !!tarefaRev.depois && !prev;
      const rev = un.conclusao ? `<p class="es-text">Conclusão registrada em <b>${esc(ctx.fmtDate(un.conclusao.data))}</b>.${un.proxima ? ` Próxima revisão: <b>${esc(ctx.fmtDate(un.proxima))}</b>${un.proxima <= ctx.today() ? ' (é hoje ou já passou)' : ''}.` : ' Ciclo de revisões cumprido.'}</p>
          ${tarefaRev ? `<div class="pc-bloco pc-rev-tarefa"><b>Tarefa desta revisão (sem consulta)</b><p class="es-text">${esc(tarefaRev.tarefa)}</p>${prev ? `<div class="pc-orig"><small>Sua previsão · ${esc(fdh(prev.em))}</small><span>${esc(prev.resposta)}</span></div><p class="es-text pc-rev-depois">${esc(tarefaRev.depois)}</p>` : ''}<p class="es-muted">${primeira ? 'Esta revisão tem duas partes. O resultado aparece depois que você guardar esta resposta. ' : ''}Responda antes de consultar. Depois confira na aula, registre o resultado abaixo e, se falhar, faça a recuperação indicada. Não marque como feita uma revisão só agendada.</p></div>` : ''}
          ${(un.revisoes || []).length ? `<ul class="es-links">${un.revisoes.map(v => `<li><span>${esc(ctx.fmtDate(v.data))} · ${v.resultado === 'retida' ? 'retida' : 'não retida'}${v.nota ? ' — ' + esc(v.nota) : ''}${v.previsao ? `<br>Previsão: ${esc(v.previsao)}` : ''}${v.resposta ? `<br>Resposta: ${esc(v.resposta)}` : ''}</span></li>`).join('')}</ul>` : ''}
          ${un.proxima ? `${tarefaRev ? `<textarea class="es-input" rows="3" id="pc-rv-r" placeholder="Sua resposta, sem consultar. Se não lembrar, escreva: não lembrei." aria-label="Sua resposta à tarefa da revisão"></textarea>` : ''}${primeira ? `<button class="es-btn es-primary es-full" data-es="pc-rev-prever" data-u="${esc(cod)}">Guardar e ver o resultado</button>` : `<input class="es-input" type="date" id="pc-rv-d" value="${ctx.today()}" aria-label="Data real da revisão"><input class="es-input" id="pc-rv-n" placeholder="Observação (opcional)" aria-label="Observação">
            <div class="es-grade es-grade2"><button class="es-btn es-bad" data-es="pc-revisao" data-v="falha" data-u="${esc(cod)}">Não retive</button><button class="es-btn es-good" data-es="pc-revisao" data-v="retida" data-u="${esc(cod)}">Retive</button></div>`}` : ''}`
        : `<p class="es-muted">Sem conclusão registrada. As revisões começam a partir da data da conclusão.</p>`;
      const blocoPiloto = antigos.length ? `<details class="es-details pc-piloto-antigo"><summary>Registros de piloto guardados (${antigos.length})</summary>
          <p class="es-muted">Ficam separados${piloto ? ' desta versão do piloto' : ' do percurso oficial'}: não contam para conclusão, domínio, revisões nem transferência. Nada foi apagado.</p>
          <ul class="es-links">${antigos.map(x => `<li><span><b>Piloto ${esc(x.versao)}</b> · ${x.etapas} etapa(s) feita(s) · ${x.respostas} resposta(s) · ${x.avaliacoes} avaliação(ões) · ${x.devolutivas} devolutiva(s) · ${x.transferencias} transferência(s)${x.conclusao ? ' · conclusão ' + esc(ctx.fmtDate(x.conclusao)) : ''}</span></li>`).join('')}</ul></details>` : '';
      return `<div class="es-card pc-acomp" data-cod="${esc(cod)}"><h2 class="es-h2">Acompanhamento · ${esc(cod)}${piloto ? ' <span class="es-badge">Piloto</span>' : ''}</h2>
        <p class="es-muted">Conclusão, domínio, retenção e transferência são registros separados. Etapas feitas não são domínio.</p>
        ${piloto ? `<p class="es-text pc-aviso">Piloto ${esc(p.rotulo || 'v' + p.versao)}: estes registros são de teste e ficam separados. Quando o conteúdo aprovado entrar, o percurso oficial começa do zero e este piloto continua guardado.</p>` : ''}
        ${blocoPiloto}
        <details class="es-details"><summary>Conclusão · ${nf} de ${ps.length} etapas</summary>
          <p class="es-muted">Concluir a unidade é um registro administrativo. Ele agenda as revisões; não declara domínio.</p>
          ${un.conclusao ? '' : `<input class="es-input" type="date" id="pc-cc-d" value="${ctx.today()}" aria-label="Data da conclusão"><button class="es-btn es-ghost es-full" data-es="pc-concluir" data-u="${esc(cod)}">Registrar conclusão da unidade</button>`}</details>
        <details class="es-details"><summary>Domínio por objetivo (NA, D0–D5)</summary><p class="es-muted">Meta ${esc(p.metaDominio || 'D3')} em cada objetivo, em tarefa inédita feita sem ajuda relevante.</p>${objs}</details>
        <details class="es-details pc-retencao"><summary>Retenção (revisões em ${iv.join(', ')} dias)</summary>${rev}
          <p class="es-muted">Ajuste os intervalos (em dias) conforme a dificuldade e a retenção observada.</p>
          <div class="pc-iv">${iv.map((n, k) => `<input class="es-input" type="number" min="1" max="365" id="pc-iv-${k}" value="${n}" aria-label="Revisão ${k + 1} (dias)">`).join('')}</div>
          <button class="es-btn es-ghost es-sm" data-es="pc-intervalos" data-u="${esc(cod)}">Salvar intervalos</button></details>
        <details class="es-details"><summary>Transferência (T0–T4)${r.transferencia.length ? ` · ${r.transferencia.length}` : ''}</summary>
          ${r.transferencia.length ? `<ul class="es-links">${r.transferencia.map(t => `<li><span>${esc(ctx.fmtDate(t.data))} · <b>${esc(t.nivel)}</b> · ${esc(t.tarefa)}${t.evidencia ? ' — ' + esc(t.evidencia) : ''}</span></li>`).join('')}</ul>` : ''}
          <input class="es-input" id="pc-tr-t" placeholder="Tarefa ou situação nova" aria-label="Tarefa">
          <select class="es-input" id="pc-tr-n" aria-label="Nível de transferência">${NIVEIS_T.map(([c, n]) => `<option value="${c}">${c} — ${n}</option>`).join('')}</select>
          <input class="es-input" type="date" id="pc-tr-d" value="${ctx.today()}" aria-label="Data">
          <textarea class="es-input" rows="2" id="pc-tr-e" placeholder="Evidência" aria-label="Evidência da transferência"></textarea>
          <button class="es-btn es-ghost es-sm" data-es="pc-transfer" data-u="${esc(cod)}">Registrar transferência</button></details></div>`;
    }
    function viewLaboratorio() {
      const labs = LISTA.filter(p => !unidadeQueFalta(p)).flatMap(p => todosPassos(p).filter(s => s.tipo === 'laboratorio').map(s => ({ p, s })));
      const atividades = ctx.catalogo().filter(m => m.tipo === 'Atividade' && m.estado !== 'arquivado');
      const atuais = [ativa()];
      const doModulo = atividades.filter(m => (m.destinos || []).some(d => atuais.includes(d[0])));
      return `<div class="es-card pc-lab"><h2 class="es-h2">Laboratório · M01</h2>
        <p class="es-muted">Experimentos por unidade. Cada um diz se reaproveita, adapta, integra ou cria a ferramenta, e tem alternativa manual sem IA.</p>
        <div class="es-mini">${labs.map(({ p, s }) => { const r = leRegistro(S, p), bl = bloq(p, r, s); return `<button class="es-urow"${bl ? ' aria-disabled="true"' : ''} data-es="pc-abrir" data-v="${esc(p.codigo)}" data-p="${esc(s.id)}"><div><b>${esc(p.codigo)} · ${esc(s.titulo)}</b><small>${s.duracao} min · ${esc({ criar: 'ferramenta criada', reusar: 'reaproveitada', adaptar: 'adaptada', integrar: 'integrada' }[s.origem] || 'ferramenta')} · sem IA</small></div><span class="es-badge ${feito(r, s.id) ? 'es-b4' : ''}">${bl ? '🔒 Bloqueado' : feito(r, s.id) ? 'Feito' : 'A fazer'}</span></button>`; }).join('') || '<p class="es-muted">Nenhum experimento cadastrado.</p>'}
        ${doModulo.map(m => `<button class="es-urow" data-es="exsub" data-v="atividades"><div><b>${esc((m.destinos[0] || [''])[0])} · ${esc(m.titulo)}</b><small>Atividade reaproveitada da Biblioteca${m.alternativaManual ? ' · tem alternativa em papel' : ''}</small></div><span class="es-badge">${esc((S.mat[m.id] && S.mat[m.id].status) || 'Quero ver')}</span></button>`).join('')}</div></div>`;
    }
    // 23/12/2026 (opção A, escolhida pelo Flavio): a Universidade abre direto no caminho das etapas. O destaque, com o
    // botão Continuar, e a parte "Mais" ficam em universidade.js; aqui saem só as peças da trilha.
    function situacaoAtual() {
      const c = continuar(), p = porCod(c.cod), prox = p && c.passo ? passoDe(p, c.passo) : null;
      return { cod: c.cod, temPercurso: !!p, subtitulo: (p && p.titulo) || '', piloto: !!p && p.estado === 'piloto', posicao: p ? posicao(p, leRegistro(S, p)) : null, proxima: prox ? prox.titulo : '', diag: diagPendente(p) };
    }
    const viewAcompanhamentos = () => ctx.modulo().unidades.map(u => porCod(u.codigo)).filter(p => p && !unidadeQueFalta(p)).map(viewAcompanhamento).join('');
    // Aquecimento opcional (25/12/2026): duas perguntas de unidades já terminadas, para lembrar outro dia e misturar assuntos.
    // Vive só na memória: não grava, não trava etapa e não conta como avaliação.
    let AQ = null;
    function bancoAquecimento() {
      const cod0 = continuar().cod, ids = g.UP_AQUECIMENTO || {};
      return LISTA.filter(p => p.codigo.slice(0, 3) === cod0.slice(0, 3) && p.codigo < cod0 && ids[p.codigo] && terminou(p)).flatMap(p => p.passos.filter(s => /-aula$/.test(s.id)).flatMap(itensDe)
        .filter(it => ids[p.codigo].includes(it.id) && it.certo && opcoesDe(null, it).length > 2).map(it => Object.assign({}, it, { id: `${p.codigo}-${it.id}`, un: p.codigo })));
    }
    function sortearAquecimento() {
      const vistas = new Set(AQ ? AQ.vistas : []), banco = bancoAquecimento();
      const novas = banco.filter(it => !vistas.has(it.id)), fila = (novas.length > 1 ? novas : banco).map(it => [Math.random(), it]).sort((a, b) => a[0] - b[0]).map(x => x[1]);
      if (novas.length <= 1) vistas.clear();
      const um = fila[0], dois = um && (fila.find(it => it.un !== um.un) || fila[1]); // de unidades diferentes, quando dá
      const itens = [um, dois].filter(Boolean); itens.forEach(it => vistas.add(it.id));
      AQ = { itens, vistas: [...vistas], escolhas: {}, aberto: !!AQ };
    }
    function viewAquecimento() {
      const banco = bancoAquecimento(); if (banco.length < 2) { AQ = null; return ''; }
      if (!AQ || AQ.itens.some(it => !banco.some(b => b.id === it.id))) { AQ = null; sortearAquecimento(); }
      const s = { id: 'aquecimento' }, prontas = AQ.itens.every(it => itemPronto(AQ, s, it));
      return `<details class="es-card es-details pc-aquecer" ${AQ.aberto ? 'open' : ''}><summary>Aquecimento opcional: duas perguntas de unidades anteriores</summary>
        <p class="es-muted">Tente lembrar antes de seguir. Não vale nota e não fica guardado.</p>
        <div class="pc-class">${AQ.itens.map(it => `<small class="es-muted">${esc(it.un)}</small>${viewItem(s, AQ, it, opcoesDe(null, it), true, false)}`).join('')}</div>
        ${prontas ? '<button class="es-btn es-ghost es-sm" data-es="pc-aquecer">Outras duas</button>' : ''}</details>`;
    }
    function cliqueAquecimento(a, v, o) {
      if (a === 'pc-aquecer') { sortearAquecimento(); ctx.render(); return true; }
      if (a !== 'pc-escolher' || !v.startsWith('aquecimento:') || !AQ) return false;
      const it = AQ.itens.find(x => `aquecimento:${x.id}` === v), e = AQ.escolhas[v];
      if (!it || !opcoesDe(null, it).some(x => x[0] === o)) return true;
      if (!e) AQ.escolhas[v] = { primeira: o }; else if (podeTentar(null, it, e) && o !== e.primeira) e.segunda = o;
      AQ.aberto = true; ctx.render(); return true;
    }
    function viewCaminho() {
      const mod = ctx.modulo(), cod0 = continuar().cod;
      const banners = mod.unidades.map(u => {
        const p = porCod(u.codigo);
        if (!p) return '';
        const falta = unidadeQueFalta(p);
        if (falta) return `<div class="es-card pc-travada"><small class="es-muted">🔒 ${esc(u.codigo)}${p.estado === 'piloto' ? ' · Piloto' : ''}</small><b>${esc(p.titulo || u.titulo)}</b><span class="es-muted">${esc(p.pergunta)} Abre quando você terminar a ${esc(falta)}.</span></div>`;
        const r = leRegistro(S, p), ps = p.passos || [], prox = proximoPasso(p, r);
        const ests = estadosEtapas(p, r).map(x => diagPendente(p) ? { id: x.id, estado: 'pendente' } : x);
        const nos = ps.map((s, i) => {
          const f = feito(r, s.id), est = ests[i].estado, atual = est === 'disponivel';
          const off = ['0', '28px', '40px', '28px', '0', '-28px', '-40px', '-28px'][i % 8];
          return `<div class="tl-no-w${atual ? ' tem-comecar' : ''}" style="transform:translateX(${off})">${atual ? '<span class="tl-comecar">Você está aqui</span>' : ''}
            <button class="tl-no pc-no ${f ? 'feita' : ''} ${atual ? 'atual' : ''} pc-${est}"${est === 'pendente' ? ' aria-disabled="true"' : ''} data-es="pc-abrir" data-v="${esc(u.codigo)}" data-p="${esc(s.id)}" aria-label="Etapa ${i + 1} de ${ps.length}: ${esc(s.titulo)}, ${ROT_ESTADO[est][0].toLowerCase()}">${f ? '✓' : est === 'pendente' ? '🔒' : est === 'adiada' ? '⏳' : esc(s.icone || String(i + 1))}</button>
            <small>${i + 1}. ${esc(s.titulo.split(':')[0])} · cerca de ${s.duracao} min</small>${est === 'pendente' ? '' : `<span class="pc-est pc-est-${est}">${ROT_ESTADO[est][0]}</span>`}</div>`;
        }).join('');
        const recs = (p.recuperacao || []).filter(s => recuperacaoAtiva(p, r, s));
        const extra = (lista, titulo, cls) => lista.length ? `<div class="pc-camada ${cls}">${titulo ? `<b>${titulo}</b>` : ''}${lista.map(s => { const bl = bloq(p, r, s); return `<button class="es-urow"${bl ? ' aria-disabled="true"' : ''} data-es="pc-abrir" data-v="${esc(u.codigo)}" data-p="${esc(s.id)}"><div><b>${esc(s.titulo)}</b><small>${s.duracao} min · ${esc(s.objetivo)}</small></div><span class="es-badge ${feito(r, s.id) ? 'es-b4' : ''}">${bl ? '🔒 Bloqueado' : feito(r, s.id) ? 'Feito' : s.camada === 'recuperacao' ? 'Recomendado' : 'Opcional'}</span></button>`; }).join('')}</div>` : '';
        const corpo = `<div class="tl-unid">${u.codigo === cod0 ? '' : `<div class="tl-banner pc-banner"><small>${esc(u.codigo)}${p.estado === 'piloto' ? ' · PILOTO' : ''}${u.codigo === ativa() ? ' · EM ESTUDO' : ' · DISPONÍVEL'}</small><b>${esc(u.titulo)}</b><span>${ps.filter(s => feito(r, s.id)).length} de ${ps.length} concluídas · ${ps.reduce((n, s) => n + s.duracao, 0)} min · ${esc(p.pergunta)}</span></div>`}
          ${p.aviso ? `<p class="es-muted pc-aviso">${esc(p.aviso)}</p>` : ''}
          ${extra(recs, 'Reforço recomendado', 'pc-rec')}
          <div class="tl-nos">${nos}</div>
          ${(p.aprofundamento || []).length ? `<details class="es-details"><summary>Aprofundamento opcional (${p.aprofundamento.length})</summary>${extra(p.aprofundamento, '', 'pc-ap')}</details>` : ''}
          ${(p.recuperacao || []).filter(s => !recs.includes(s)).length ? `<details class="es-details"><summary>${recs.length ? 'Outros reforços' : 'Reforço (use se algo ficou difícil)'}</summary>${extra(p.recuperacao.filter(s => !recs.includes(s)), '', 'pc-rec')}</details>` : ''}</div>`;
        return u.codigo < cod0 ? `<details class="es-details pc-anterior"><summary>${esc(u.codigo)} · ${esc(p.titulo || u.titulo)} (rever)</summary>${corpo}</details>` : corpo;
      }).join('');
      return `<div class="tl-caminho">${banners || '<p class="es-muted">Nenhum percurso cadastrado.</p>'}</div>`;
    }
    function resumo(p) {
      return resumoTexto(p, { registro: leRegistro(S, p), mat: S.mat || {}, catalogo: ctx.catalogo(),
        titulo: (ctx.unidadeDoc(p.codigo) || {}).titulo || '', hoje: ctx.today() });
    }
    // Etapa aberta, ou '' quando não há: aí a Universidade mostra a trilha.
    function viewEtapa() {
      const p = porCod(S.pcUn), s = p && S.pcPasso ? passoDe(p, S.pcPasso) : null;
      return s && !bloq(p, leRegistro(S, p), s) ? viewPasso(p, s) : '';
    }

    // ---- ações (devolve true quando tratou o clique)
    function clique(el) {
      const a = el.dataset.es, v = el.dataset.v;
      const val = id => { const x = g.document.getElementById(id); return x ? x.value : ''; };
      // Correção (21/12/2026): sem etapa aberta (S.pcUn vazio, ex.: primeira visita), as ações do Acompanhamento
      // valem para a unidade mostrada na trilha. Antes elas eram ignoradas em silêncio.
      // Os botões do Acompanhamento dizem a unidade (data-u), para nunca gravar na unidade errada.
      if (cliqueAquecimento(a, v, el.dataset.o)) return true;
      flushRascunhos();
      const p = (el.dataset.u && porCod(el.dataset.u)) || porCod(S.pcUn) || porCod(unAtual());
      const ir = (cod, passo) => { S.pcUn = cod; S.pcPasso = passo || ''; ctx.save(); ctx.render(); g.scrollTo && g.scrollTo(0, 0); };
      if (a === 'pc-continuar') { abrirContinuar(); return true; }
      if (a === 'pc-abrir') {
        const pa = porCod(v), sa = pa && el.dataset.p ? passoDe(pa, el.dataset.p) : null, falta = sa ? bloq(pa, leRegistro(S, pa), sa) : '';
        if (falta) { ctx.toast(`Bloqueada. Conclua antes: ${falta.split(':')[0]}.`); return true; }
        S.tab = 'percurso'; ir(v, el.dataset.p || ''); return true;
      }
      if (a === 'pc-voltar') { ir(S.pcUn, ''); return true; }
      if (a === 'pc-seguir') {
        // Só o percurso oficial, com devolutiva registrada, avança a unidade ativa. O piloto nunca avança.
        const pa = porCod(S.pcUn);
        if (pa && pa.estado !== 'piloto' && leRegistro(S, pa).devolutivas.length && ctx.proximaUnidade(pa.codigo) === v && ativa() === pa.codigo) ctx.definirAtiva(v);
        ir(v, ''); ctx.toast(`Trilha de ${v}.`); return true;
      }
      if (a === 'pc-q') { ctx.abrirQ(); return true; }
      if (!p) return a.startsWith('pc-');
      const cod = p.codigo;
      if (a === 'pc-guardar' || a === 'pc-corrigir') {
        const [sid, cid] = v.split(':'), t = val(`pc-c-${sid}-${cid}`).trim();
        if (!t) { ctx.toast('Escreva a resposta antes de guardar.'); return true; }
        const r = regDe(S, p), x = r.respostas[v] || (r.respostas[v] = {}), sc = passoDe(p, sid), ini = ((sc ? camposDe(sc).find(c => c.id === cid) : null) || {}).inicio;
        // Frase para completar: a resposta guardada é a frase inteira (se a pessoa já não a escreveu desde o começo).
        const completo = ini && !t.toLowerCase().startsWith(ini.toLowerCase()) ? `${ini} ${t}` : t;
        if (a === 'pc-guardar' && !x.original) { x.original = { texto: completo, em: new Date().toISOString() }; if (r.rascunhos) delete r.rascunhos[v]; }
        else { x.correcoes = Array.isArray(x.correcoes) ? x.correcoes : []; const ult = x.correcoes[x.correcoes.length - 1]; if ((ult ? ult.texto : x.original.texto) === t) { ctx.toast('Nada mudou.'); return true; } x.correcoes.push({ texto: t, em: new Date().toISOString() }); }
        ctx.save(); ctx.render(); ctx.toastSalvo(a === 'pc-guardar' ? 'Resposta confirmada. Ela fica guardada como a original.' : 'Correção guardada. A original continua lá.'); return true;
      }
      if (a === 'pc-bloco') {
        const s = passoDe(p, v), r = regDe(S, p); if (!s || !(s.blocos || []).length) return true;
        const n = Math.min(Math.max(0, +r.blocos[v] || 0), s.blocos.length - 1), b = s.blocos[n];
        if ((b.campos || []).some(c => !c.opcional && !(r.respostas[`${v}:${c.id}`] || {}).original)) { ctx.toast('Guarde a resposta deste bloco antes.'); return true; }
        r.blocos[v] = Math.min(n + 1, s.blocos.length - 1); ctx.save(); ctx.render(); ctx.toastSalvo('Próxima parte aberta.'); return true;
      }
      if (a === 'pc-pista') {
        const s = passoDe(p, v), r = regDe(S, p); if (!s || s.tipo === 'avaliacao' || !(s.pistas || []).length) return true;
        const n = Math.min(+r.pistas[v] || 0, s.pistas.length); if (n >= s.pistas.length) return true;
        r.pistas[v] = n + 1;
        r.ajudas.push({ id: novoId('aj'), passo: v, origem: 'Pista do app', texto: `Pista ${n + 1} de ${s.pistas.length}: ${s.pistas[n]}`, em: new Date().toISOString() });
        ctx.save(); ctx.render(); ctx.toastSalvo('Pista aberta e registrada como ajuda.'); return true;
      }
      if (a === 'pc-pedido-q') {
        const s = passoDe(p, v); if (!s || s.tipo === 'avaliacao') return true;
        const t = pedidoQ(p, s), abrir = () => ctx.abrirQ();
        if (g.navigator && g.navigator.clipboard && g.navigator.clipboard.writeText) g.navigator.clipboard.writeText(t).then(() => { ctx.toast('Pedido copiado. Cole no QUANTUM, no modo IA.'); abrir(); }, () => { ctx.toast('Não deu para copiar sozinho.'); abrir(); });
        else { ctx.toast('Não deu para copiar sozinho.'); abrir(); }
        return true;
      }
      if (a === 'pc-escolher') {
        const [sid0, iid0] = v.split(':'), r = regDe(S, p), s0 = passoDe(p, sid0), ant = r.escolhas[v];
        const it0 = sid0 === SONDA ? (p.sondagem || {})[iid0] : s0 && itensDe(s0).find(x => x.id === iid0);
        if (!it0 || !opcoesDe(s0, it0).some(x => x[0] === el.dataset.o)) return true;
        if (ant) { // segunda tentativa: a primeira escolha não muda
          if ((s0 && s0.retornoAoFinal) || !podeTentar(s0, it0, ant) || el.dataset.o === ant.primeira) return true;
          ant.segunda = el.dataset.o; ctx.save(); ctx.render(); return true;
        }
        if (s0 && s0.tipo === 'classificar' && (s0.campos || []).some(c => !c.opcional && !(r.respostas[`${s0.id}:${c.id}`] || {}).original)) { ctx.toast('Guarde suas justificativas antes de escolher.'); return true; }
        r.escolhas[v] = { primeira: el.dataset.o, em: new Date().toISOString() }; ctx.save(); ctx.render(); return true;
      }
      if (a === 'pc-ajuda') {
        const t = val('pc-aj-t-' + v).trim(); if (!t) { ctx.toast('Descreva a ajuda.'); return true; }
        regDe(S, p).ajudas.push({ id: novoId('aj'), passo: v, origem: val('pc-aj-o-' + v) || 'Outra', texto: t, em: new Date().toISOString() });
        ctx.save(); ctx.render(); ctx.toastSalvo('Ajuda registrada à parte.'); return true;
      }
      if (a === 'pc-mat') {
        const id = el.dataset.id, s0 = todosPassos(p).find(s => (s.materiais || []).some(m => m.ref === id));
        const m = s0 ? materialDe(s0.materiais.find(x => x.ref === id), ctx.catalogo()) : null;
        if (!m || faltasMaterial(m).length) { ctx.toast('Material pendente: não pode ser concluído.'); return true; }
        S.mat[id] = Object.assign({}, S.mat[id], { status: v }); ctx.save(); ctx.render(); ctx.toastSalvo('Status do material: ' + v + '.'); return true;
      }
      if (a === 'pc-feito') {
        const s = passoDe(p, v), r = regDe(S, p);
        if (!s) return true;
        if (s.tipo === 'classificar' && (s.itens || []).some(it => !r.escolhas[`${s.id}:${it.id}`] || (it.depois && !itemPronto(r, s, it)))) { ctx.toast('Responda todas as frases antes.'); return true; }
        if (!naUltimaParte(s, r) || itensBloco(s).some(it => !itemPronto(r, s, it))) { ctx.toast('Ainda há partes desta etapa para fazer.'); return true; }
        // Todos os campos obrigatórios (os marcados "opcional" ficam de fora), inclusive os dos blocos da aula.
        const exig = obrigatorios(s);
        if (exig.some(c => !(r.respostas[`${s.id}:${c.id}`] || {}).original)) { ctx.toast(s.tipo === 'laboratorio' ? 'Guarde todas as partes do experimento antes.' : 'Guarde sua resposta antes de marcar como feita.'); return true; }
        if (s.tipo === 'avaliacao' && !r.devolutivas.length) { ctx.toast('Registre a devolutiva antes de marcar esta etapa.'); return true; }
        r.passos[s.id] = { feito: ctx.today() };
        const prox = s.camada === 'principal' ? proximoPasso(p, r) : null;
        if (s.tipo === 'classificar' && errosClassificar(p, r, s.id)) { S.pcPasso = ''; ctx.toast('Feita. Há um reforço recomendado na trilha.'); }
        else S.pcPasso = prox ? prox.id : '';
        ctx.save(); ctx.render(); g.scrollTo && g.scrollTo(0, 0);
        if (!(s.tipo === 'classificar' && errosClassificar(p, r, s.id))) ctx.toastSalvo(prox ? 'Etapa feita. Próxima etapa aberta.' : 'Etapa feita.');
        return true;
      }
      if (a === 'pc-termo') { // definição curta, logo abaixo do parágrafo; não redesenha a tela
        const par = el.closest('p') || el.parentElement, ab = par.nextElementSibling, mesmo = ab && ab.classList.contains('pc-def') && ab.dataset.k === v;
        if (ab && ab.classList.contains('pc-def')) { ab.remove(); par.querySelectorAll('.pc-termo').forEach(b => b.setAttribute('aria-expanded', 'false')); }
        if (mesmo || !(p.termos || {})[v]) return true;
        const d = g.document.createElement('p'); d.className = 'es-text pc-def'; d.dataset.k = v; d.setAttribute('role', 'status'); d.textContent = p.termos[v];
        par.after(d); el.setAttribute('aria-expanded', 'true'); return true;
      }
      if (a === 'pc-adiar') {
        const s = passoDe(p, v), r = regDe(S, p); if (!s || !s.adiavel || feito(r, v)) return true;
        r.passos[v] = { adiado: ctx.today() }; const px = proximoPasso(p, r); S.pcPasso = px && px.id !== v ? px.id : '';
        ctx.save(); ctx.render(); g.scrollTo && g.scrollTo(0, 0); ctx.toastSalvo('Prática pendente. Ela continua na trilha para fazer depois.'); return true;
      }
      if (a === 'pc-alternativa') {
        const s = passoDe(p, v), r = regDe(S, p), t = val('pc-alt-' + v).trim(); if (!s || !adiado(r, v)) return true;
        if (!t) { ctx.toast('Diga que atividade o professor aceitou.'); return true; }
        r.passos[v] = { feito: ctx.today(), alternativa: t }; S.pcPasso = ''; ctx.save(); ctx.render(); ctx.toastSalvo('Atividade equivalente registrada.'); return true;
      }
      if (a === 'pc-desfeito') { const r = regDe(S, p); delete r.passos[v]; ctx.save(); ctx.render(); return true; }
      if (a === 'pc-copiar') {
        const t = resumo(p), fim = ok => ctx.toast(ok ? 'Resumo copiado. Volte ao ChatGPT e escreva "Pronto, estudei".' : 'Não deu para copiar sozinho: abra "Ver o texto do resumo" e copie de lá.');
        const area = g.document.querySelector('.pc-resumo');
        if (g.navigator && g.navigator.clipboard && g.navigator.clipboard.writeText) g.navigator.clipboard.writeText(t).then(() => fim(true), () => { if (area) { area.closest('details').open = true; area.select(); } fim(false); });
        else { if (area) { area.closest('details').open = true; area.select(); } fim(false); }
        return true;
      }
      if (a === 'pc-devolutiva') {
        const d = val('pc-dv-d'), t = val('pc-dv-t').trim();
        if (!ctx.validIso(d) || d > ctx.today()) { ctx.toast('Informe a data real da devolutiva (não futura).'); return true; }
        if (!t) { ctx.toast('Escreva a devolutiva.'); return true; }
        const r = regDe(S, p); r.devolutivas.push({ id: novoId('dv'), data: d, texto: t, em: new Date().toISOString() });
        const sAval = (p.passos || []).find(s => s.tipo === 'avaliacao'); if (sAval && !feito(r, sAval.id)) r.passos[sAval.id] = { feito: ctx.today() };
        ctx.save(); ctx.render(); ctx.toastSalvo('Devolutiva registrada.'); return true;
      }
      if (a === 'pc-avaliar') {
        const o = v, d = val(`pc-av-d-${o}`), nivel = val(`pc-av-n-${o}`), ev = val(`pc-av-e-${o}`).trim();
        const indep = !!(g.document.getElementById(`pc-av-i-${o}`) || {}).checked, crit = !!(g.document.getElementById(`pc-av-c-${o}`) || {}).checked;
        if (!ctx.validIso(d) || d > ctx.today()) { ctx.toast('Informe a data real da avaliação (não futura).'); return true; }
        if (ctx.nivelRank(nivel) >= 3 && (!ev || !indep)) { ctx.toast('D3 ou mais exige evidência descrita de tarefa inédita feita sem ajuda relevante.'); return true; }
        const falta = ctx.nivelRank(nivel) >= 3 && praticasPendentes(p, leRegistro(S, p)).find(s => (s.objetivos || []).includes(o));
        if (falta) { ctx.toast(`Prática pendente: ${falta.titulo.split(':')[0]}. Faça antes de registrar D3 ou mais.`); return true; }
        if (nivel !== 'NA' && !ev) { ctx.toast('Descreva a evidência.'); return true; }
        const u = regDe(S, p), k = o;
        (u.aval[k] = Array.isArray(u.aval[k]) ? u.aval[k] : []).push({ data: d, nivel, modalidade: val(`pc-av-m-${o}`) || 'Formativa', evidencia: ev, erroCritico: crit, independente: indep, registradoEm: new Date().toISOString() });
        u.aval[k].sort((x, y) => x.data.localeCompare(y.data));
        ctx.save(); ctx.render(); ctx.toastSalvo('Avaliação registrada.'); return true;
      }
      if (a === 'pc-intervalos') {
        const l = [0, 1, 2, 3].map(k => parseInt(val('pc-iv-' + k), 10));
        if (!intervalosValidos(l)) { ctx.toast('Use 4 números crescentes, de 1 a 365 dias.'); return true; }
        regDe(S, p).intervalos = l; ctx.save(); ctx.render(); ctx.toastSalvo('Intervalos salvos: ' + l.join(', ') + ' dias.'); return true;
      }
      if (a === 'pc-concluir') {
        const d = val('pc-cc-d'); if (!ctx.validIso(d) || d > ctx.today()) { ctx.toast('Informe a data real da conclusão (não futura).'); return true; }
        const r = regDe(S, p), iv = intervalosValidos(r.intervalos) ? r.intervalos : INTERVALOS_PADRAO;
        r.conclusao = { data: d }; r.passoRev = 0; r.proxima = addDias(d, iv[0]);
        ctx.save(); ctx.render(); ctx.toastSalvo(`Conclusão registrada. Primeira revisão em ${ctx.fmtDate(r.proxima)}.`); return true;
      }
      if (a === 'pc-rev-prever') {
        const r = regDe(S, p), t = tarefaDaRevisao(p, r), resposta = val('pc-rv-r').trim(); if (!t || !t.depois || previsaoDe(r)) return true;
        if (!resposta) { ctx.toast('Escreva o que você espera antes de ver o resultado.'); return true; }
        r.revAberta = { proxima: r.proxima, resposta, em: new Date().toISOString() }; ctx.save(); ctx.render(); ctx.toastSalvo('Previsão guardada. Agora veja o resultado.'); return true;
      }
      if (a === 'pc-revisao') {
        const d = val('pc-rv-d'); if (!ctx.validIso(d) || d > ctx.today()) { ctx.toast('Informe a data real da revisão (não futura).'); return true; }
        const r = regDe(S, p), iv = intervalosValidos(r.intervalos) ? r.intervalos : INTERVALOS_PADRAO, ok = v === 'retida';
        // Marcar sem responder mediria só a sensação de lembrar: com tarefa na tela, a resposta vem antes.
        const t = tarefaDaRevisao(p, r), prev = t && t.depois ? previsaoDe(r) : null, tarefa = t ? t.tarefa + (t.depois ? '\n' + t.depois : '') : '', resposta = val('pc-rv-r').trim();
        if (t && t.depois && !prev) { ctx.toast('Guarde primeiro a sua previsão.'); return true; }
        if (tarefa && !resposta) { ctx.toast('Responda à tarefa antes de marcar. Se não lembrar, escreva "não lembrei".'); return true; }
        r.revisoes.push(Object.assign({ data: d, resultado: ok ? 'retida' : 'falha', nota: val('pc-rv-n').trim(), etapa: r.passoRev || 0 }, resposta ? { tarefa, resposta } : {}, prev ? { previsao: prev.resposta, previsaoEm: prev.em } : {}));
        if (ok) { r.passoRev = (r.passoRev || 0) + 1; r.proxima = r.passoRev < iv.length ? addDias(d, iv[r.passoRev]) : ''; } else r.proxima = addDias(d, 1);
        ctx.save(); ctx.render(); ctx.toastSalvo(ok ? (r.proxima ? `Retida. Próxima revisão em ${ctx.fmtDate(r.proxima)}.` : 'Retida. Ciclo de revisões cumprido.') : 'Registrado. Reveja, pratique e teste de novo amanhã.'); return true;
      }
      if (a === 'pc-transfer') {
        const t = val('pc-tr-t').trim(), d = val('pc-tr-d');
        if (!t) { ctx.toast('Descreva a tarefa.'); return true; }
        if (!ctx.validIso(d) || d > ctx.today()) { ctx.toast('Informe a data real (não futura).'); return true; }
        regDe(S, p).transferencia.push({ id: novoId('tr'), data: d, tarefa: t, nivel: val('pc-tr-n') || 'T0', evidencia: val('pc-tr-e').trim(), em: new Date().toISOString() });
        ctx.save(); ctx.render(); ctx.toastSalvo('Transferência registrada.'); return true;
      }
      return a.startsWith('pc-');
    }
    const intervalos = cod => { const r = porCod(cod) ? leRegistro(S, porCod(cod)) : registroVazio(); return intervalosValidos(r.intervalos) ? r.intervalos : INTERVALOS_PADRAO; };
    // Revisões devidas só do percurso oficial (o piloto não entra na agenda do dia).
    const revisoesDevidas = () => LISTA.filter(p => p.estado !== 'piloto').map(p => ({ cod: p.codigo, r: leRegistro(S, p) })).filter(x => x.r.proxima && x.r.proxima <= ctx.today());
    // Salvamento automático do rascunho (antes de existir a resposta original). Um temporizador por campo; qualquer
    // clique, a saída do campo e a página escondida gravam na hora o que estiver pendente.
    const pendentesRasc = new Map();
    function gravaRasc(k) {
      const x = pendentesRasc.get(k); if (!x) return;
      g.clearTimeout(x.timer); pendentesRasc.delete(k);
      const r = regDe(S, x.p); if ((r.respostas[k] || {}).original) return;
      if (String(x.texto).trim()) r.rascunhos[k] = { texto: String(x.texto).slice(0, 20000), em: new Date().toISOString() }; else delete r.rascunhos[k];
      ctx.save();
      const av = g.document && g.document.querySelector(`[data-v="${k}"][data-es="pc-rascunho"]`);
      const m = av && av.parentElement && av.parentElement.querySelector('.pc-rasc'); if (m) m.textContent = 'Rascunho salvo automaticamente.';
    }
    function flushRascunhos() { [...pendentesRasc.keys()].forEach(gravaRasc); }
    function rascunho(k, texto, imediato) {
      const p = porCod(S.pcUn); if (!p || !/^[a-z0-9-]+:[a-z0-9-]+$/.test(k || '')) return false;
      const ant = pendentesRasc.get(k); if (ant) g.clearTimeout(ant.timer);
      pendentesRasc.set(k, { p, texto, timer: g.setTimeout(() => gravaRasc(k), 600) });
      if (imediato) gravaRasc(k);
      return true;
    }
    if (g.document && g.addEventListener) {
      g.document.addEventListener('focusout', e => { if (e.target && e.target.dataset && e.target.dataset.es === 'pc-rascunho') gravaRasc(e.target.dataset.v); }, true);
      g.document.addEventListener('visibilitychange', () => { if (g.document.visibilityState === 'hidden') flushRascunhos(); });
      g.addEventListener('pagehide', flushRascunhos);
    }
    // Redesenhar a etapa (abrir uma dica, marcar uma opção) não pode apagar o que está digitado em campos sem rascunho:
    // correção, ajuda, devolutiva e revisão. O campo que o próprio botão grava fica de fora.
    const campoGravado = (a, v) => a === 'pc-corrigir' ? `pc-c-${v.replace(':', '-')}` : a === 'pc-ajuda' ? `pc-aj-t-${v}`
      : a === 'pc-devolutiva' ? 'pc-dv-t' : a === 'pc-revisao' || a === 'pc-rev-prever' ? 'pc-rv-r' : '';
    function cliqueSemPerder(el) {
      const d = g.document, sai = campoGravado(el.dataset.es, el.dataset.v || '');
      const antes = !d ? [] : [...d.querySelectorAll('#main-content textarea[id^="pc-"]')]
        .filter(t => t.dataset.es !== 'pc-rascunho' && t.id !== sai && t.value !== t.defaultValue).map(t => ({ t, id: t.id, valor: t.value, base: t.defaultValue }));
      const tela = `${S.pcUn}|${S.pcPasso}`, r = clique(el);
      if (tela === `${S.pcUn}|${S.pcPasso}`) antes.forEach(x => {
        const n = d.getElementById(x.id);
        if (!n || n === x.t || n.defaultValue !== x.base) return; // o campo não foi redesenhado ou já mudou de conteúdo
        n.value = x.valor;
        for (let e = n.closest('details'); e; e = e.parentElement && e.parentElement.closest('details')) e.open = true;
      });
      return r;
    }

    return { viewEtapa, viewCaminho, viewAquecimento, viewAcompanhamentos, viewLaboratorio, situacaoAtual, clique: cliqueSemPerder, continuar, abrirContinuar, intervalos, ativa, revisoesDevidas, rascunho, lista: () => LISTA.slice(), porCod, resumo: cod => porCod(cod) ? resumo(porCod(cod)) : '' };
  }

  g.UPPercurso = Object.freeze({ marcar, validar, materialDe, faltasMaterial, proximoPasso, resumoTexto, criar, intervalosValidos, errosClassificar, INTERVALOS_PADRAO, TIPOS_MATERIAL, camposDe,
    ondeFica, regDe, leRegistro, registrosPiloto, estadosEtapas, posicao, bloqueio, praticasPendentes, itensDe });
})(typeof window !== 'undefined' ? window : globalThis);
