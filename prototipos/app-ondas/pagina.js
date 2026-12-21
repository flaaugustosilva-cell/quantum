(() => {
  'use strict';
  const aula = globalThis.AULA_EXEMPLO, get = id => document.getElementById(id), caixas = [];
  const novo = (tag, texto) => Object.assign(document.createElement(tag), { textContent: texto || '' });
  for (const e of aula.evidencias) {
    const linha = novo('label'), caixa = novo('input');
    caixa.type = 'checkbox'; caixa.checked = true; caixa.value = e.id;
    caixa.onchange = () => { get('resposta').hidden = true; };   // a resposta antiga deixou de valer
    linha.append(caixa, ' ' + e.fonte);
    get('evidencias').append(linha); caixas.push(caixa);
  }
  document.querySelector('form').onsubmit = ev => {
    ev.preventDefault();
    if (!get('pergunta').value.trim()) return;
    const r = globalThis.UPConsultaAula.consultar(aula, get('pergunta').value, caixas.filter(c => !c.checked).map(c => c.value));
    get('texto').textContent = r.texto;
    get('base').textContent = r.premissas.length ? 'Com base em: ' + r.premissas.map(p => p.fonte === 'pergunta' ? 'sua pergunta' : p.fonte).join('; ') + '.' : '';
    get('resposta').hidden = false;
  };
})();
