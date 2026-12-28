// Universidade Pessoal — Conta QUANTUM: cópia central cifrada (P5, 20/12/2026).
// Os estudos continuam guardados em cada aparelho (funciona sem internet). Com a conta ligada, o app também guarda
// uma cópia na ponte privada do Flavio (Cloudflare), CIFRADA AQUI com AES-GCM. A chave vem do código da conta
// (20 bytes aleatórios, mostrado uma vez) e nunca sai dos aparelhos: a ponte só vê um bloco ilegível.
//
// Regras:
// 1. Entrar na conta num aparelho = digitar o código. O aparelho também precisa estar autorizado na ponte (o mesmo
//    usado pelo QUANTUM). Revogar = tirar a impressão do aparelho na ponte ou "Sair da conta" no aparelho.
// 2. Receber: a cópia de outro aparelho é JUNTADA pelo backup integral (app/backup.js, modo "mesclar"): o que falta
//    aqui entra, nada daqui é apagado e cada divergência fica guardada em "up_conflitos_restauracao". A junção só é
//    gravada quando o estudante toca em "Atualizar" (o app recarrega), nunca no meio de uma atividade.
// 3. Enviar: só depois de juntar o que veio de fora (gravação condicional na ponte: base = última versão juntada).
//    Assim uma cópia nunca apaga a de outro aparelho. Reenviar o mesmo conteúdo não cria versão nova.
// 4. Nada aqui é obrigatório: sem conta, o app funciona como antes.
// Limites conhecidos (revisão independente de 20/12): a ponte usa Workers KV, sem gravação atômica; numa corrida rara,
// a cópia de um aparelho pode ser sobrescrita, mas volta a subir na sincronização seguinte (nada se perde nos
// aparelhos). A chave fica no IndexedDB da origem flaaugustosilva-cell.github.io: não publique outro site com
// JavaScript nessa mesma conta do GitHub Pages (ou use um domínio próprio), porque ele poderia usar a chave.
(function (g) {
  'use strict';
  const FORMATO = 'qc/1';
  const META = 'up_conta_v1';                 // estado da conta neste aparelho (sem segredos)
  const SAL = 'quantum-conta/1';
  const ITERACOES = 310000;
  const ALFABETO = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; // sem I, O, 0, 1
  const INTERVALO_MS = 5 * 60 * 1000;
  const N = g.UPNucleo, B = g.UPBackup;

  const b64url = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  const deB64url = t => Uint8Array.from(atob(t.replace(/-/g, '+').replace(/_/g, '/') + '='.repeat((4 - t.length % 4) % 4)), c => c.charCodeAt(0));
  const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
  const sha256 = async t => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)));

  // ---------------------------------------------------------------- código e chave
  function novoCodigo() {
    const bytes = crypto.getRandomValues(new Uint8Array(20));
    let bits = 0, valor = 0, out = '';
    for (const b of bytes) { valor = (valor << 8) | b; bits += 8; while (bits >= 5) { out += ALFABETO[(valor >>> (bits - 5)) & 31]; bits -= 5; } }
    return out.match(/.{4}/g).join('-'); // 32 letras em 8 grupos
  }
  const normalizar = c => String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, '').replace(/O/g, '0').replace(/I/g, '1');
  const codigoValido = c => { const n = normalizar(c); return n.length === 32 && [...n].every(x => ALFABETO.includes(x)); };
  async function derivarChave(codigo, extraivel = false) {
    const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(normalizar(codigo)), 'PBKDF2', false, ['deriveKey']);
    return crypto.subtle.deriveKey({ name: 'PBKDF2', salt: new TextEncoder().encode(SAL), iterations: ITERACOES, hash: 'SHA-256' },
      base, { name: 'AES-GCM', length: 256 }, extraivel, ['encrypt', 'decrypt']);
  }

  // ---------------------------------------------------------------- cifrar e decifrar (gzip quando o navegador tem)
  async function comprimir(bytes) {
    if (typeof CompressionStream !== 'function') return { bytes, z: 0 };
    const s = new Blob([bytes]).stream().pipeThrough(new CompressionStream('gzip'));
    return { bytes: new Uint8Array(await new Response(s).arrayBuffer()), z: 1 };
  }
  async function descomprimir(bytes, z) {
    if (!z) return bytes;
    if (typeof DecompressionStream !== 'function') throw new Error('sem_gzip');
    const s = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Uint8Array(await new Response(s).arrayBuffer());
  }
  async function cifrar(texto, chave) {
    const { bytes, z } = await comprimir(new TextEncoder().encode(texto));
    const iv = crypto.getRandomValues(new Uint8Array(12));
    const c = await crypto.subtle.encrypt({ name: 'AES-GCM', iv, additionalData: new TextEncoder().encode(FORMATO) }, chave, bytes);
    return { f: FORMATO, iv: b64url(iv), c: b64url(c), z };
  }
  async function decifrar(bloco, chave) {
    if (!bloco || bloco.f !== FORMATO) throw new Error('formato');
    let claro;
    try { claro = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: deB64url(bloco.iv), additionalData: new TextEncoder().encode(FORMATO) }, chave, deB64url(bloco.c)); }
    catch (e) { throw new Error('codigo_errado'); }
    return new TextDecoder().decode(await descomprimir(new Uint8Array(claro), bloco.z));
  }

  // ---------------------------------------------------------------- chave guardada (IndexedDB, não exportável)
  function banco() {
    return new Promise((ok, falha) => { const r = indexedDB.open('quantum_conta', 1); r.onupgradeneeded = () => r.result.createObjectStore('conta'); r.onsuccess = () => ok(r.result); r.onerror = () => falha(r.error); });
  }
  async function loja(modo, fazer) {
    const db = await banco();
    try { return await new Promise((ok, falha) => { const tx = db.transaction('conta', modo), r = fazer(tx.objectStore('conta')); tx.oncomplete = () => ok(r && r.result); tx.onerror = tx.onabort = () => falha(tx.error); }); }
    finally { db.close(); }
  }
  const chaveGuardada = async () => { try { const k = await loja('readonly', l => l.get('chave')); return k instanceof CryptoKey ? k : null; } catch (e) { return null; } };

  // ---------------------------------------------------------------- estado (sem segredos)
  function lerMeta() {
    const r = N ? N.ler(META) : { estado: 'vazio' };
    const v = r.estado === 'ok' ? r.valor : {};
    return { ativa: v.ativa === true, versao: typeof v.versao === 'string' ? v.versao : null, enviado: typeof v.enviado === 'string' ? v.enviado : '',
      sincronizadoEm: typeof v.sincronizadoEm === 'string' ? v.sincronizadoEm : '', pendente: typeof v.pendente === 'string' ? v.pendente : null,
      impressao: typeof v.impressao === 'string' ? v.impressao : '' };
  }
  const gravarMeta = mudanca => !!N && N.gravar(META, Object.assign(lerMeta(), mudanca));

  // Impressão do conteúdo de estudo (para saber se há algo novo a enviar): só os registros principais.
  // Só os registros principais vão para a nuvem: cópias de segurança e quarentenas ficam em cada aparelho (senão
  // cada junção criaria uma cópia nova, que viajaria e se multiplicaria nos outros aparelhos).
  function soPrincipais() {
    const st = g.localStorage, ks = B.PRINCIPAIS.filter(k => { try { return st.getItem(k) !== null; } catch (e) { return false; } });
    return { get length() { return ks.length; }, key: i => ks[i] ?? null, getItem: k => (ks.includes(k) ? st.getItem(k) : null) };
  }
  async function impressaoLocal() {
    const b = await B.criar(soPrincipais());
    return { b, h: await sha256(JSON.stringify(b.registros) + JSON.stringify(b.copias || {})) };
  }

  // A cópia central ganharia algo se recebesse os registros deste aparelho? Mesma regra da junção, no sentido inverso.
  function faltaNaCopia(analise, b) {
    const ks = Object.keys(analise.registros);
    const central = { length: ks.length, key: i => ks[i] ?? null, getItem: k => (ks.includes(k) ? JSON.stringify(analise.registros[k]) : null) };
    return B.planejar({ registros: b.registros, copias: b.copias || {}, criadoEm: b.criadoEm }, 'mesclar', central).mudancas > 0;
  }

  // ---------------------------------------------------------------- sincronizar
  // Cada entrada ou saída da conta começa outra sessão; o que ainda corre da anterior não envia nem grava mais nada.
  let sessao = 0;
  let emCurso = null, sessaoEmCurso = 0, recebida = null, ilegivel = null; // ilegivel = versão da ponte cifrada com outro código // recebida = { versao, analise } aguardando "Atualizar"
  const estadoTela = { msg: '', erro: false, estado: '' };
  // De qual conta são `recebida` e `ilegivel`. Outra aba pode sair ou trocar: aí o que esta aba guardava não vale mais.
  const contaAtual = () => { const m = lerMeta(); return m.ativa ? m.impressao : null; };
  let contaVista = contaAtual();
  function mesmaConta() {
    if (contaAtual() === contaVista) return true;
    contaVista = contaAtual(); sessao++; recebida = null; ilegivel = null;
    return false;
  }
  function avisar(msg, erro) { estadoTela.msg = msg; estadoTela.erro = !!erro; desenhar(); }

  async function sincronizar({ silencioso = false } = {}) {
    mesmaConta();
    // Sobrou uma sincronização da conta anterior: espera ela parar e faz a da conta atual.
    while (emCurso && sessaoEmCurso !== sessao) await emCurso.catch(() => {});
    if (emCurso) return emCurso;
    sessaoEmCurso = sessao;
    emCurso = (async () => {
      const r = await ciclo(silencioso);
      // Outro aparelho enviou no meio do caminho: lê de novo uma vez. Se veio algo novo, o botão "Atualizar" aparece;
      // se não falta nada aqui, o envio é refeito sobre a versão atual. Uma vez só, para não insistir numa disputa.
      return r.estado === 'conflito' ? ciclo(silencioso) : r;
    })().finally(() => { emCurso = null; desenharChip(); });
    desenharChip();
    return emCurso;
  }
  // Uma segunda aba pode assumir enquanto a primeira aguarda a ponte.
  const atrasada = () => N && N.atrasada && N.atrasada();
  // A conta pode mudar durante a espera: "Sair" nesta aba (sessao) ou em outra (registro da conta).
  function vigia() {
    const minha = sessao, m = lerMeta();
    return () => { const a = lerMeta(); return atrasada() || minha !== sessao || !a.ativa || a.impressao !== m.impressao; };
  }
  function parada() {
    // Sem isto, "Sincronizando..." ficaria na tela para sempre. O aviso de quem saiu ou entrou na conta não é trocado.
    mesmaConta();
    if (estadoTela.estado === 'andamento') {
      fim('parada', atrasada() ? 'Esta janela está desatualizada. Recarregue o App para sincronizar.' : 'A conta mudou em outra janela deste aparelho.');
    }
    return { estado: 'parada' };
  }
  async function ciclo(silencioso) {
    if (atrasada()) return parada();
    const meta = lerMeta();
    if (!meta.ativa) return { estado: 'sem_conta' };
    const mudou = vigia();
    const P = g.UPPonte, chave = await chaveGuardada();
    if (mudou()) return parada();
    if (!P || !P.configurada()) return fim('sem_ponte', 'Ligue a IA online na Conversa deste aparelho: a cópia central usa a mesma ponte.');
    if (!chave) return fim('sem_chave', 'Digite o código da conta de novo neste aparelho.');
    let r;
    try { r = await P.cofre('GET'); } catch (e) { return mudou() ? parada() : fim('rede', 'Sem conexão com a ponte agora. Seus estudos continuam salvos neste aparelho.'); }
    if (mudou()) return parada();
    if (r.status !== 200 || !r.dados) return fim('ponte', mensagemPonte(r));
    const remoto = r.dados.cofre;
    if (remoto && recebida && recebida.versao === remoto.versao) return fim('recebida', 'Chegaram estudos de outro aparelho.');
    if (remoto && remoto.versao !== meta.versao) {
      let texto;
      try { texto = await decifrar(remoto.dados, chave); }
      catch (e) { if (mudou()) return parada(); ilegivel = remoto.versao; return fim('codigo', e.message === 'codigo_errado' ? 'A cópia central foi criada com outro código. Confira o código da conta.' : 'Não deu para ler a cópia central.'); }
      const analise = await B.analisar(texto);
      if (mudou()) return parada();
      if (!analise.ok) return fim('copia', 'A cópia central está danificada; nada foi alterado aqui.');
      const plano = B.planejar(analise, 'mesclar');
      if (plano.mudancas) { recebida = { versao: remoto.versao, analise }; gravarMeta({ pendente: remoto.versao }); return fim('recebida', 'Chegaram estudos de outro aparelho.'); }
      // Nada a juntar: este aparelho já tem tudo. Se falta algo daqui na cópia central (por exemplo, ela foi
      // sobrescrita por outro aparelho numa corrida na ponte), "enviado" zera e ela volta a subir agora (revisão
      // independente do P5, achado 1). Se nada mudou aqui desde o
      // último envio e não falta nada lá, não reenvia: senão dois aparelhos em dia ficariam
      // trocando cópias iguais sem parar.
      const { b, h } = await impressaoLocal();
      if (mudou()) return parada();
      gravarMeta({ versao: remoto.versao, enviado: h !== meta.enviado || faltaNaCopia(analise, b) ? '' : h, pendente: null });
    }
    return enviar(chave, mudou);
  }
  async function enviar(chave, mudou, baseForcada) {
    const meta = lerMeta();
    if (baseForcada !== undefined) meta.versao = baseForcada;
    const { b, h } = await impressaoLocal();
    if (mudou()) return parada();
    if (h === meta.enviado && meta.versao) return fim('ok', '', true);
    const dados = await cifrar(JSON.stringify(b), chave);
    let r;
    if (mudou()) return parada();
    try { r = await g.UPPonte.cofre('POST', { base: meta.versao, dados }); } catch (e) { return mudou() ? parada() : fim('rede', 'Sem conexão com a ponte agora. Seus estudos continuam salvos neste aparelho.'); }
    if (mudou()) return parada();
    if (r.status === 409) { gravarMeta({ enviado: '' }); return fim('conflito', 'Outro aparelho enviou antes. Toque em "Sincronizar agora" para juntar.'); }
    if (r.status !== 200 || !r.dados || typeof r.dados.cofre_versao !== 'string') return fim('ponte', mensagemPonte(r));
    gravarMeta({ versao: r.dados.cofre_versao, enviado: h, pendente: null });
    return fim('ok', '', true);
  }
  function fim(estado, msg, ok) {
    if (ok) gravarMeta({ sincronizadoEm: new Date().toISOString() });
    estadoTela.msg = msg; estadoTela.erro = !ok && estado !== 'recebida'; estadoTela.estado = estado;
    desenhar();
    return { estado };
  }
  function mensagemPonte(r) {
    const e = r && r.dados && r.dados.erro;
    return e === 'cofre_sem_configuracao' ? 'A cópia central ainda não foi ligada na ponte (falta a ligação COFRE no painel da Cloudflare).'
      : e === 'nao_autorizado' ? 'Este aparelho ainda não está autorizado na ponte.'
      : e === 'ponte_desligada' ? 'A ponte está desligada.' : e === 'hora_errada' ? 'Acerte a data e a hora automáticas deste aparelho.'
      : e === 'limite' ? 'Muitas sincronizações seguidas. Espere um minuto.' : 'A ponte não respondeu como esperado. Tente mais tarde.';
  }
  // Grava a cópia recebida (junção) e recarrega o app. Só por toque do estudante.
  function aplicarRecebida() {
    if (!mesmaConta() || !recebida) return false;
    const r = B.aplicar(B.planejar(recebida.analise, 'mesclar'));
    if (!r.ok) { avisar('Não deu para juntar agora; nada foi alterado. Feche e abra o app.', true); return false; }
    gravarMeta({ versao: recebida.versao, pendente: null });
    recebida = null;
    if (N && N.congelar) N.congelar();
    setTimeout(() => { try { g.location.reload(); } catch (e) {} }, 300);
    return true;
  }

  // ---------------------------------------------------------------- entrar, criar e sair
  async function ativar(codigo) {
    if (!codigoValido(codigo)) throw new Error('codigo_invalido');
    const chave = await derivarChave(codigo);
    await loja('readwrite', l => l.put(chave, 'chave'));
    const imp = (await sha256('conta:' + normalizar(codigo))).slice(0, 8);
    sessao++; recebida = null; ilegivel = null;
    gravarMeta({ ativa: true, versao: null, enviado: '', pendente: null, impressao: imp, sincronizadoEm: '' });
    contaVista = contaAtual(); estadoTela.estado = '';
    return imp;
  }
  async function sair() {
    // Primeiro o registro: nenhum envio que ainda não partiu sai depois do toque. O que já partiu não volta.
    sessao++; recebida = null; ilegivel = null;
    gravarMeta({ ativa: false, versao: null, enviado: '', pendente: null });
    contaVista = null; estadoTela.estado = '';
    try { await loja('readwrite', l => l.delete('chave')); } catch (e) {}
  }

  // ---------------------------------------------------------------- interface (dentro de "Cópia dos estudos")
  let codigoMostrar = '', entrando = false;
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  function quando(iso) {
    const d = new Date(iso); if (isNaN(d)) return '';
    const min = Math.round((Date.now() - d) / 60000);
    return min < 1 ? 'agora' : min < 60 ? `há ${min} min` : d.toLocaleString('pt-BR', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
  }
  function html() {
    const m = lerMeta();
    const aviso = estadoTela.msg ? `<p class="es-text" data-conta-msg="${estadoTela.erro ? 'erro' : 'ok'}">${esc(estadoTela.msg)}</p>` : '';
    let corpo;
    if (codigoMostrar) corpo = `<p class="es-text">Anote este código e guarde-o fora do aparelho. Ele é a chave da sua cópia central: sem ele, ninguém (nem a ponte) consegue ler seus estudos, e ele não pode ser recuperado.</p>
      <p class="up-conta-codigo" data-conta="codigo">${esc(codigoMostrar)}</p><button class="es-btn es-primary es-sm" data-conta="anotei">Já anotei</button>`;
    else if (!m.ativa) corpo = entrando
      ? `<label class="es-text">Código da conta<input class="es-input" data-conta="campo" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="XXXX-XXXX-XXXX-XXXX-XXXX-XXXX-XXXX-XXXX"></label>
         <div class="es-row"><button class="es-btn es-primary es-sm" data-conta="entrar-ok">Entrar</button><button class="es-btn es-ghost es-sm" data-conta="cancelar">Cancelar</button></div>`
      : `<p class="es-muted">Guarde também uma cópia central, cifrada neste aparelho, para continuar os estudos no PC e no celular.</p>
         <div class="es-row"><button class="es-btn es-ghost es-sm" data-conta="criar">Criar conta</button><button class="es-btn es-ghost es-sm" data-conta="entrar">Já tenho o código</button></div>`;
    else corpo = `<p class="es-muted">Conta ${esc(m.impressao)} · ${m.sincronizadoEm ? 'sincronizada ' + esc(quando(m.sincronizadoEm)) : 'ainda não sincronizada'}</p>
      ${recebida ? '<button class="es-btn es-primary es-sm" data-conta="aplicar">Atualizar com os estudos do outro aparelho</button><small class="es-muted">Juntar acrescenta o que falta e não apaga nada; o que você apagou num aparelho pode voltar do outro.</small>' : ''}
      ${ilegivel ? '<button class="es-btn es-ghost es-sm" data-conta="substituir">Perdi o código antigo: trocar a cópia central pela deste aparelho</button>' : ''}
      <div class="es-row"><button class="es-btn es-ghost es-sm" data-conta="sincronizar">Sincronizar agora</button><button class="es-btn es-ghost es-sm" data-conta="sair">Sair da conta neste aparelho</button></div>`;
    return `<div class="up-conta" id="up-conta"><b>Conta QUANTUM</b>${aviso}${corpo}</div>`;
  }
  // Situação para o sinal do cabeçalho: null sem conta. "ok" vale para a última sincronização, com a hora dela.
  function situacao() {
    const m = lerMeta();
    if (!m.ativa) return null;
    if (emCurso) return { nivel: 'espera', texto: 'Sincronizando' };
    if (recebida) return { nivel: 'novo', texto: 'Chegaram estudos' };
    if (estadoTela.estado === 'rede' || (g.navigator && g.navigator.onLine === false)) return { nivel: 'espera', texto: 'Sem conexão: envio depois' };
    if (estadoTela.erro) return { nivel: 'atencao', texto: 'Ver a conta' };
    return m.sincronizadoEm ? { nivel: 'ok', texto: 'Sincronizado ' + quando(m.sincronizadoEm) } : { nivel: 'espera', texto: 'Ainda não sincronizado' };
  }
  function desenharChip() {
    const el = g.document && g.document.getElementById('sinc'); if (!el) return;
    const s = situacao();
    el.hidden = !s; if (!s) return;
    el.dataset.nivel = s.nivel; el.title = s.texto; el.setAttribute('aria-label', 'Conta QUANTUM: ' + s.texto);
    el.querySelector('span').textContent = s.texto;
  }
  function desenhar() {
    desenharChip();
    const el = g.document && g.document.getElementById('up-conta');
    if (el) el.outerHTML = html();
  }
  async function clique(acao) {
    try {
      if (N && N.atrasada && N.atrasada()) {
        if (acao === 'anotei') codigoMostrar = '';
        return avisar('Esta janela está desatualizada. Recarregue o App para mexer na conta.', true);
      }
      if (!mesmaConta() && ['sincronizar', 'aplicar', 'substituir', 'sair'].includes(acao)) return avisar('A conta mudou em outra janela deste aparelho. Confira antes de continuar.', true);
      if (acao === 'criar') { const c = novoCodigo(); await ativar(c); codigoMostrar = c; estadoTela.msg = ''; desenhar(); }
      else if (acao === 'anotei') { codigoMostrar = ''; desenhar(); await sincronizar(); }
      else if (acao === 'entrar') { entrando = true; estadoTela.msg = ''; desenhar(); }
      else if (acao === 'cancelar') { entrando = false; desenhar(); }
      else if (acao === 'entrar-ok') {
        const campo = g.document.querySelector('#up-conta [data-conta="campo"]');
        if (!codigoValido(campo && campo.value)) { avisar('O código tem 32 letras e números (8 grupos de 4). Confira e tente de novo.', true); entrando = true; return; }
        await ativar(campo.value); entrando = false; estadoTela.msg = ''; desenhar(); await sincronizar();
      }
      else if (acao === 'sincronizar') { estadoTela.estado = 'andamento'; avisar('Sincronizando...'); await sincronizar(); }
      else if (acao === 'aplicar') aplicarRecebida();
      else if (acao === 'substituir' && ilegivel) {
        // Só por toque explícito: a cópia central antiga (de outro código, ilegível aqui) é trocada pela deste aparelho.
        const mudou = vigia(), base = ilegivel; ilegivel = null; estadoTela.estado = 'andamento'; avisar('Enviando...');
        const chave = await chaveGuardada();
        if (mudou()) parada(); else await enviar(chave, mudou, base);
      }
      else if (acao === 'sair') { await sair(); estadoTela.msg = 'Este aparelho saiu da conta. Os estudos continuam aqui e a cópia central continua na ponte.'; desenhar(); }
    } catch (e) { avisar('Não deu para concluir agora. Seus estudos continuam salvos neste aparelho.', true); }
  }
  if (g.document) {
    g.document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('#up-conta [data-conta]'); if (b && b.tagName === 'BUTTON') clique(b.dataset.conta); });
    // Sincroniza ao abrir (depois de as áreas carregarem), a cada 5 minutos com o app à vista e ao sair do app.
    const auto = () => { if (lerMeta().ativa && !g.document.hidden) sincronizar({ silencioso: true }).catch(() => {}); };
    g.setTimeout(auto, 3000);
    g.setInterval(() => { desenharChip(); auto(); }, INTERVALO_MS);
    // A internet voltou: envia o que ficou esperando, sem o estudante precisar lembrar.
    g.addEventListener('online', () => { desenharChip(); (emCurso || Promise.resolve()).catch(() => {}).then(auto); }); // espera a tentativa que já estava falhando
    g.addEventListener('offline', desenharChip);
    // A conta mudou em outra aba: a tela daqui acompanha na hora.
    g.addEventListener('storage', e => { if (e.key === META && !mesmaConta()) avisar('A conta mudou em outra janela deste aparelho.'); });
    // O sinal do cabeçalho só leva ao bloco da conta; juntar continua sendo um toque em "Atualizar".
    const chip = g.document.getElementById('sinc');
    if (chip) chip.addEventListener('click', () => { if (g.__universidade && g.__universidade.abrirConta) g.__universidade.abrirConta(); if (!recebida) auto(); });
    desenharChip();
    g.document.addEventListener('visibilitychange', () => { if (g.document.hidden && lerMeta().ativa && !recebida) sincronizar({ silencioso: true }).catch(() => {}); });
  }

  // P11: pedido curto para o PC, cifrado com a chave da conta (o PC decifra com o mesmo código).
  async function pedidoCifrado(texto) {
    if (!lerMeta().ativa) return null;
    const chave = await chaveGuardada();
    if (!chave) return null;
    return cifrar(JSON.stringify({ pedido: String(texto).slice(0, 400), em: new Date().toISOString() }), chave);
  }
  g.UPConta = Object.freeze({ FORMATO, META, html, sincronizar, ativar, sair, novoCodigo, codigoValido, normalizar, derivarChave, cifrar, decifrar, pedidoCifrado,
    situacao, aplicarRecebida, temRecebida: () => !!recebida, lerMeta });
})(typeof window !== 'undefined' ? window : globalThis);
