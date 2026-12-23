// Universidade Pessoal — figuras interativas das aulas (M01.U01 v3.1, 23/12/2026).
// Desenhos em SVG feitos para o app: funcionam sem internet, sem IA e sem nenhum arquivo de fora.
// O percurso só diz o nome da figura (campo "figura"); aqui ficam o desenho e o que acontece ao tocar.
// O estado (luz acesa, letras à vista...) fica só na memória: nada daqui é nota nem registro do estudante.
(function (g) {
  'use strict';
  const est = {}; // estado de cada figura enquanto o app está aberto
  const de = nome => est[nome] || (est[nome] = {});
  const botao = (nome, acao, texto, extra) => `<button type="button" class="es-btn es-ghost es-sm" data-fig-a="${nome}:${acao}"${extra || ''}>${texto}</button>`;
  const num = (n, casas) => n.toFixed(casas).replace('.', ',');

  // ---- contas (puras, testadas em Node)
  const N_AR = 1.00, N_AGUA = 1.33;
  // Lei da refração, da água para o ar. Recebe e devolve graus, medidos a partir da linha perpendicular à superfície.
  function refratar(graus) {
    const s = N_AGUA / N_AR * Math.sin(graus * Math.PI / 180);
    return s > 1 ? null : Math.asin(s) * 180 / Math.PI; // null = a luz não sai da água (reflexão interna total)
  }
  const LINHA = { x0: 20, x1: 300 }; // a linha tem 280 de largura; o meio é 160
  const desvio = x => (x - (LINHA.x0 + LINHA.x1) / 2) / (LINHA.x1 - LINHA.x0) * 100; // em % do comprimento da linha
  const LETRAS = 'A O A E U A I O A E A';
  const SEGUNDOS = 6;

  // ---- desenhos
  const svg = (alt, w, h, corpo) => `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${alt}"><rect width="${w}" height="${h}" rx="12" fill="#f8fafc"/>${corpo}</svg>`;
  const DESENHO = {
    lapis: () => svg('Um copo com água e um lápis inclinado. Na altura da água, a parte de baixo do lápis aparece deslocada em relação à parte de cima.', 320, 220,
      `<path d="M96 40 L108 206 H212 L224 40" fill="none" stroke="#64748b" stroke-width="4" stroke-linejoin="round"/>
       <path d="M101 104 H219 L212 203 H108 Z" fill="#7dd3fc" opacity=".55"/><path d="M101 104 H219" stroke="#0369a1" stroke-width="2"/>
       <g stroke-linecap="butt"><path d="M236 12 L172 104" stroke="#d97706" stroke-width="11"/><path d="M240 6 L234 15" stroke="#be185d" stroke-width="11"/>
       <path d="M157 104 L121 184" stroke="#b45309" stroke-width="12"/><path d="M121 184 L114 199" stroke="#1e293b" stroke-width="6"/></g>`),
    forma: () => { const on = de('forma').luz; return svg(on ? 'Com a luz acesa: um casaco pendurado num cabide de pé, ao lado da porta.' : 'Um quarto escuro. Ao lado da porta há uma forma alta e escura.', 320, 220,
      `<rect width="320" height="220" fill="${on ? '#fef3c7' : '#1e2440'}"/><rect x="30" y="30" width="86" height="180" fill="${on ? '#b98a5b' : '#2c3557'}"/><circle cx="104" cy="124" r="4" fill="${on ? '#78350f' : '#475069'}"/>
       <g ${on ? '' : 'fill="#0b1024"'}><rect x="205" y="34" width="8" height="172" ${on ? 'fill="#78350f"' : ''}/><rect x="180" y="204" width="58" height="7" ${on ? 'fill="#78350f"' : ''}/>
       <ellipse cx="209" cy="44" rx="${on ? 25 : 21}" ry="${on ? 8 : 17}" ${on ? 'fill="#334155"' : ''}/>
       <path d="M209 58 C184 62 172 74 169 100 L164 172 H184 L187 184 H231 L234 172 H254 L249 100 C246 74 234 62 209 58Z" ${on ? 'fill="#1d4ed8"' : ''}/></g>
       ${on ? '<path d="M209 60 V184 M194 62 L209 84 L224 62" stroke="#dbeafe" stroke-width="3" fill="none"/><g fill="#dbeafe"><circle cx="215" cy="104" r="3"/><circle cx="215" cy="128" r="3"/><circle cx="215" cy="152" r="3"/></g>' : ''}`); },
    simbolo: () => { const v = de('simbolo').v || 'letras';
      const S = x => `<path d="M${x} 24 V84 M${x + 17} 24 C${x + 50} 20 ${x + 50} 52 ${x + 21} 53 C${x + 56} 54 ${x + 52} 90 ${x + 17} 84" fill="none" stroke="#1e293b" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>`;
      const T = (x, y, t) => `<text x="${x}" y="${y}" font-size="66" font-weight="700" font-family="Arial, sans-serif" fill="#475569" text-anchor="middle">${t}</text>`;
      if (v === 'lado') return svg('Os dois desenhos do meio, lado a lado, sem nada em volta. São iguais.', 320, 108, S(74) + S(200));
      return v === 'letras' ? svg('A letra A, um desenho formado por um traço e uma curva dupla, e a letra C.', 320, 108, T(70, 77, 'A') + S(136) + T(250, 77, 'C'))
        : svg('O número 12, um desenho formado por um traço e uma curva dupla, e o número 14.', 320, 108, T(64, 77, '12') + S(136) + T(256, 77, '14')); },
    luz: () => { const a = de('luz').a === undefined ? 30 : de('luz').a, b = refratar(a), X = 160, Y = 110, L = 95, r = x => x * Math.PI / 180;
      const x1 = X - Math.sin(r(a)) * L, y1 = Y + Math.cos(r(a)) * L, x2 = X + Math.sin(r(b)) * L, y2 = Y - Math.cos(r(b)) * L, x3 = X + Math.sin(r(a)) * L, y3 = Y - Math.cos(r(a)) * L;
      return svg(a ? `A luz sobe pela água com inclinação de ${a} graus e segue no ar com inclinação de ${Math.round(b)} graus: muda de direção.` : 'A luz sobe reta pela água e continua reta no ar: não muda de direção.', 320, 220,
        `<rect x="0" y="${Y}" width="320" height="110" fill="#7dd3fc" opacity=".5"/><path d="M0 ${Y}H320" stroke="#0369a1" stroke-width="2"/><path d="M${X} 8V212" stroke="#64748b" stroke-dasharray="5 6"/>
         <text x="10" y="26" font-size="16" fill="#334155">ar</text><text x="10" y="206" font-size="16" fill="#0c4a6e">água</text>
         ${a ? `<path d="M${X} ${Y}L${x3.toFixed(1)} ${y3.toFixed(1)}" stroke="#94a3b8" stroke-width="3" stroke-dasharray="3 6"/>` : ''}
         <path d="M${x1.toFixed(1)} ${y1.toFixed(1)}L${X} ${Y}L${x2.toFixed(1)} ${y2.toFixed(1)}" stroke="#c2410c" stroke-width="5" fill="none" stroke-linejoin="round"/><circle cx="${x1.toFixed(1)}" cy="${y1.toFixed(1)}" r="6" fill="#c2410c"/>`); },
    linhas: () => { const e = de('linhas'), x = e.x === undefined ? 205 : e.x, m = (LINHA.x0 + LINHA.x1) / 2, Y = 56;
      const seta = (px, d) => `<path d="M${px + 20 * d} ${Y - 20}L${px} ${Y}L${px + 20 * d} ${Y + 20}" fill="none" stroke="#1e293b" stroke-width="4" stroke-linejoin="round"/>`;
      return svg('Uma linha horizontal com três setas: uma em cada ponta e uma no meio, que você move.', 332, 112,
        `<path d="M${LINHA.x0} ${Y}H${LINHA.x1}" stroke="#1e293b" stroke-width="4"/>${seta(LINHA.x0, 1)}${seta(LINHA.x1, 1)}${seta(x, -1).replace(/1e293b/g, 'be185d')}
         ${e.fim ? `<path d="M${m} ${Y - 34}V${Y + 34}" stroke="#0f766e" stroke-width="3" stroke-dasharray="5 4"/><text x="${m}" y="108" font-size="14" fill="#0f766e" text-anchor="middle">meio medido</text>` : ''}`); }
  };
  const PARTES = {
    lapis: () => '',
    forma: () => botao('forma', 'luz', de('forma').luz ? 'Apagar a luz' : 'Acender a luz'),
    letras: () => { const e = de('letras'); return e.on ? '' : `${botao('letras', 'mostrar', e.visto ? 'Mostrar de novo' : `Mostrar as letras por ${SEGUNDOS} segundos`)} ${botao('letras', 'fixo', 'Ver sem tempo')}`; },
    simbolo: () => { const v = de('simbolo').v || 'letras'; return [['letras', 'Entre letras'], ['numeros', 'Entre números'], ['lado', 'Só o desenho']].map(([k, t]) => botao('simbolo', k, t, ` aria-pressed="${k === v}"`)).join(' '); },
    luz: () => `<label class="es-label">Inclinação da luz dentro da água<input type="range" min="0" max="45" step="5" value="${de('luz').a === undefined ? 30 : de('luz').a}" data-fig-r="luz"></label>`,
    linhas: () => { const e = de('linhas'), x = e.x === undefined ? 205 : e.x; return `<label class="es-label">Mova a seta rosa até onde parece ser o meio<input type="range" min="60" max="260" step="1" value="${x}" data-fig-r="linhas"${e.fim ? ' disabled' : ''}></label>${e.fim ? botao('linhas', 'nova', 'Tentar de novo') : botao('linhas', 'medir', 'Parei aqui: mostrar a medida')}`; }
  };
  const LEGENDA = {
    lapis: () => 'Desenho feito para o app. No seu copo a imagem pode ser diferente.',
    forma: () => de('forma').luz ? 'Com a luz acesa dá para ver mais: era um casaco.' : 'O que dá para registrar só com esta luz?',
    letras: () => { const e = de('letras'); return e.on ? 'Conte só as letras A.' : e.visto ? 'As letras sumiram. Havia 5 letras A.' : 'Você vai contar as letras A. Prepare-se e toque no botão.'; },
    simbolo: () => ({ letras: 'O que você lê no meio?', numeros: 'E agora, o que você lê no meio?', lado: 'É o mesmo desenho nas duas vezes. O que mudou foi o que estava em volta.' })[de('simbolo').v || 'letras'],
    luz: () => { const a = de('luz').a === undefined ? 30 : de('luz').a; return a ? `Na água: ${a}°. No ar: ${Math.round(refratar(a))}°. A luz mudou de direção.` : 'Na água: 0°. No ar: 0°. A luz passou reta, sem mudar de direção.'; },
    linhas: () => { const e = de('linhas'); if (!e.fim) return 'Olhe só com os olhos. A medida aparece depois.';
      const d = desvio(e.x === undefined ? 205 : e.x); return Math.abs(d) < 0.2 ? 'Diferença: 0% do comprimento da linha. Você acertou o meio.' : `Diferença: ${num(Math.abs(d), 1)}% do comprimento da linha, para a ${d > 0 ? 'direita' : 'esquerda'}.`; }
  };
  DESENHO.letras = () => { const e = de('letras'); return `<p class="fig-letras">${e.on ? LETRAS.split(' ').map(l => `<span>${l}</span>`).join(' ') : '<span aria-hidden="true">• • •</span>'}</p>`; };
  const NOMES = Object.freeze(Object.keys(PARTES));
  const miolo = n => `${DESENHO[n]()}<p class="es-muted fig-leg" role="status">${LEGENDA[n]()}</p><div class="es-row fig-acoes">${PARTES[n]()}</div>`;
  const html = n => NOMES.includes(n) ? `<figure class="pc-figura" data-fig="${n}">${miolo(n)}</figure>` : '';

  // ---- toques. Redesenha só a figura, sem mexer no resto da tela (o que está sendo escrito continua no campo).
  function redesenhar(n, foco) {
    g.document.querySelectorAll(`[data-fig="${n}"]`).forEach(f => { f.innerHTML = miolo(n); if (foco) { const b = f.querySelector('.fig-acoes [aria-pressed="true"], .fig-acoes button, .fig-acoes input:not([disabled])'); if (b) b.focus({ preventScroll: true }); } });
  }
  let relogio = 0;
  function acao(n, a) {
    const e = de(n);
    if (n === 'forma') e.luz = !e.luz;
    else if (n === 'simbolo') e.v = a;
    else if (n === 'linhas') { e.fim = a === 'medir'; if (a === 'nova') e.x = e.x > 160 ? 100 : 225; }
    else if (n === 'letras') { e.on = true; e.visto = true; g.clearTimeout(relogio); if (a === 'mostrar') relogio = g.setTimeout(() => { e.on = false; redesenhar('letras', true); }, SEGUNDOS * 1000); else e.fixo = true; }
    redesenhar(n, true);
  }
  if (g.document && g.document.addEventListener) {
    g.document.addEventListener('click', ev => { const b = ev.target.closest && ev.target.closest('[data-fig-a]'); if (!b) return; const [n, a] = b.dataset.figA.split(':'); if (NOMES.includes(n)) acao(n, a); });
    g.document.addEventListener('input', ev => {
      const n = ev.target.dataset && ev.target.dataset.figR; if (!NOMES.includes(n)) return;
      const v = +ev.target.value; if (n === 'luz') de(n).a = v; else de(n).x = v;
      const f = ev.target.closest('[data-fig]'), s = f && f.querySelector('svg'); if (!s) return;
      s.outerHTML = DESENHO[n](); f.querySelector('.fig-leg').textContent = LEGENDA[n](); // o controle continua no dedo
    });
  }
  g.UPFiguras = Object.freeze({ NOMES, html, refratar, desvio, LETRAS });
})(typeof window !== 'undefined' ? window : globalThis);
