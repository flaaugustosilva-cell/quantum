(() => {
  'use strict';
  const idx = UPConsultaAulas.preparar(UP_BASE_AULAS), caixa = document.getElementById('resposta');
  const novo = (tag, texto, classe) => Object.assign(document.createElement(tag), { textContent: texto, className: classe || '' });
  const deOnde = b => b.origem === 'aula' ? 'Aula ' + b.u : b.origem === 'caderno' ? 'Caderno' + (b.u ? ' · ' + b.u : '') : 'Currículo · ' + b.u;
  function cartao(b, classe) {
    const futura = b.tipo === 'futura', texto = futura ? `Você ainda vai estudar isso em “${b.t}”.` : (b.t && b.tipo !== 'autor' && b.tipo !== 'ligacao' ? b.t + ': ' : '') + b.x;
    const p = novo('p', texto, classe);
    if (b.tipo === 'exemplo') p.prepend(novo('small', 'Exercício: ' + b.q));
    p.append(novo('small', deOnde(b)));
    return p;
  }
  document.querySelector('form').onsubmit = ev => {
    ev.preventDefault();
    const pergunta = document.getElementById('pergunta').value.trim();
    if (!pergunta) return;
    const r = UPConsultaAulas.consultar(idx, pergunta), saida = [];
    if (r.tipo === 'nada') saida.push(novo('p', r.perto ? 'Não encontrei uma resposta para isso. O mais perto que achei:' : 'Não encontrei isso nas suas aulas.', 'principal'), ...(r.perto ? [cartao(r.perto)] : []));
    if (r.tipo === 'futura') saida.push(novo('p', 'Isso ainda não está nas aulas que você estudou.', 'principal'));
    if (r.principal) saida.push(cartao(r.principal, 'principal'), ...r.mais.map(b => cartao(b)));
    if (r.ligacoes.length) saida.push(novo('h2', r.principal ? 'Ligações' : 'No currículo'), ...r.ligacoes.map(b => cartao(b)));
    caixa.replaceChildren(...saida);
  };
})();
