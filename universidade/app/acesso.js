// Acessibilidade (22/12/2026): ajuda quem usa leitor de tela (TalkBack, VoiceOver, NVDA) ou teclado. Não lê nem grava dados.
// 1. As telas são redesenhadas a cada toque, e o botão tocado deixa de existir: o foco caía no início da página. Aqui ele
//    volta para o mesmo botão, se ainda houver, ou vai para o título da tela nova.
// 2. Janelas de aviso: o foco entra nelas, não escapa com Tab e volta para o botão que abriu. Esc fecha.
// 3. O resultado de um exercício é falado, sem precisar procurar na tela.
(() => {
  'use strict';
  const d = document, main = d.getElementById('main-content');
  if (!main) return;
  const FOCAVEIS = 'button:not([disabled]),a[href],input:not([disabled]),select:not([disabled]),textarea:not([disabled]),summary,[tabindex="0"]';
  const visivel = el => el.getClientRects().length > 0;
  const semFoco = () => !d.activeElement || d.activeElement === d.body || !visivel(d.activeElement);

  function janela() {
    const copia = d.querySelector('#up-backup [role="dialog"]'); if (copia) return copia;
    const base = d.getElementById('modal-overlay');
    return base && !base.classList.contains('hidden') ? base.querySelector('[role="dialog"]') : null;
  }

  // Mesmo botão depois do redesenho: mesmos atributos data-* (ou id) e mesmo nome. Se houver mais de um igual, não adivinha.
  function igual(velho) {
    if (velho.isConnected) return visivel(velho) && !velho.disabled ? velho : null;
    if (velho.id) return main.querySelector('#' + CSS.escape(velho.id));
    const attrs = [...velho.attributes].filter(a => a.name.startsWith('data-'));
    if (!attrs.length) return null;
    const achados = [...main.querySelectorAll(velho.tagName + attrs.map(a => `[${a.name}="${CSS.escape(a.value)}"]`).join(''))]
      .filter(x => x.textContent === velho.textContent && !x.disabled && visivel(x));
    return achados.length === 1 ? achados[0] : null;
  }
  function focarTela() {
    const alvo = [...main.querySelectorAll('h1,h2,h3,.tl-enun')].find(visivel) || main;
    if (!alvo.hasAttribute('tabindex')) { alvo.setAttribute('tabindex', '-1'); alvo.setAttribute('data-foco-tela', ''); }
    alvo.focus({ preventScroll: true });
  }

  let abriu = null, haviaJanela = false, ultimo = null, quando = 0; // ultimo: último botão usado, para telas que se desenham em duas partes
  function acertar(origem) {
    const j = janela();
    if (j) {
      if (!haviaJanela) abriu = origem;
      haviaJanela = true;
      if (!j.contains(d.activeElement)) { const p = [...j.querySelectorAll(FOCAVEIS)].find(visivel); if (p) p.focus(); }
      return;
    }
    if (haviaJanela) { haviaJanela = false; origem = abriu; abriu = null; if (!semFoco()) return; }
    else if (!semFoco()) return;
    if (!origem) return;
    const mesmo = igual(origem);
    if (mesmo) mesmo.focus({ preventScroll: true }); else focarTela();
  }
  const agendar = el => { ultimo = el; quando = Date.now(); setTimeout(() => acertar(el), 0); };
  const interativo = t => t && t.closest && t.closest(FOCAVEIS);
  d.addEventListener('click', e => { const el = interativo(e.target); if (el && visivel(el)) agendar(el); }, true); // o clique automático no campo de arquivo escondido não conta
  d.addEventListener('keydown', e => {
    const j = janela();
    if (j && e.key === 'Tab') {
      const l = [...j.querySelectorAll(FOCAVEIS)].filter(visivel), i = l.indexOf(d.activeElement);
      if (l.length && (i < 0 || (e.shiftKey ? i === 0 : i === l.length - 1))) { e.preventDefault(); l[e.shiftKey ? l.length - 1 : 0].focus(); }
      return;
    }
    if (j && e.key === 'Escape') { const f = j.querySelector('[data-upb="fechar"]'); if (f) f.click(); }
    if (e.key === 'Enter' || e.key === 'Escape') { agendar(interativo(e.target)); }
  }, true);

  const voz = d.createElement('div');
  voz.id = 'up-voz'; voz.className = 'up-so-leitor'; voz.setAttribute('role', 'status');
  d.body.appendChild(voz);
  let falado = '';
  new MutationObserver(() => {
    if (ultimo && Date.now() - quando < 2000 && semFoco()) setTimeout(() => acertar(ultimo), 0);
    const r = main.querySelector('.tl-fb,.rv-check,.tl-ouvi');
    const texto = r ? [...r.querySelectorAll(':scope > b,:scope > span,:scope > small')].map(x => x.textContent.trim()).join(' ') || r.textContent.trim() : '';
    if (texto !== falado) { falado = texto; voz.textContent = texto; }
  }).observe(main, { childList: true, subtree: true });
  // Janela que abre sozinha depois (por exemplo, quando o arquivo escolhido termina de ser lido).
  new MutationObserver(() => { if (!!janela() !== haviaJanela) acertar(ultimo); }).observe(d.body, { childList: true });
})();
