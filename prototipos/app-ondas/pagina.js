(() => {
  'use strict';
  const aula = globalThis.AULA_EXEMPLO, API = globalThis.UPConsultaAula, get = id => document.getElementById(id), caixas = [];
  const novo = (tag, texto) => Object.assign(document.createElement(tag), { textContent: texto || '' });
  const NOMES = { v: 'A velocidade', f: 'A frequência', l: 'O comprimento de onda' };
  const UNIDADES = { v: ['m/s', 'km/h', 'km/s'], f: ['Hz', 'kHz', 'MHz'], l: ['m', 'cm', 'mm'] };
  const OPCOES = [['', 'segue o que a aula diz'], ['1', 'não muda'], ['2', 'dobra'], ['3', 'triplica'], ['4', 'quadruplica'],
    ['1/2', 'cai pela metade'], ['1/3', 'cai para um terço'], ['1/4', 'cai para um quarto'], ['passa', 'passa a ser…']];
  const linhas = {};
  let pendente = null;
  const limpar = () => { get('resposta').hidden = true; get('confirmar').hidden = true; pendente = null; };   // a resposta antiga deixou de valer
  for (const e of aula.evidencias) {
    const linha = novo('label'), caixa = novo('input');
    caixa.type = 'checkbox'; caixa.checked = true; caixa.value = e.id;
    linha.append(caixa, ' ' + e.fonte);
    get('evidencias').append(linha); caixas.push(caixa);
  }
  const seletor = opcoes => { const s = novo('select'); for (const [valor, nome] of opcoes) s.append(Object.assign(novo('option', nome), { value: valor })); return s; };
  for (const g of 'vfl') {
    const linha = novo('label', NOMES[g] + ' '), como = seletor(OPCOES), extra = novo('span'), numero = novo('input'), unidade = seletor(UNIDADES[g].map(u => [u, u]));
    numero.type = 'text'; numero.inputMode = 'decimal'; numero.setAttribute('aria-label', 'Novo valor'); unidade.setAttribute('aria-label', 'Unidade');
    extra.hidden = true; extra.append(' ', numero, ' ', unidade);
    linha.append(como, extra); get('mudancas').append(linha);
    linhas[g] = { linha, como, extra, numero, unidade };
  }
  const ajustar = () => { for (const g of 'vfl') { linhas[g].linha.hidden = g === get('alvo').value; linhas[g].extra.hidden = linhas[g].como.value !== 'passa'; } };
  document.querySelector('main').addEventListener('input', () => { limpar(); ajustar(); });
  ajustar();
  function responder(pedido) {
    const r = API.calcular(aula, pedido, caixas.filter(c => !c.checked).map(c => c.value));
    get('texto').textContent = r.texto;
    get('base').textContent = r.premissas.length ? 'Com base em: ' + r.premissas.map(p => p.fonte === 'pergunta' ? 'sua pergunta' : p.fonte).join('; ') + '.' : '';
    get('resposta').hidden = false;
  }
  get('montar').onsubmit = ev => {
    ev.preventDefault(); limpar();
    const mudancas = [];
    for (const g of 'vfl') {
      const { linha, como, numero, unidade } = linhas[g];
      if (linha.hidden || !como.value) continue;
      mudancas.push(como.value === 'passa' ? { grandeza: g, momento: 'final', valor: numero.value.trim().replace(',', '.'), unidade: unidade.value } : { grandeza: g, fator: como.value });
    }
    responder({ alvo: get('alvo').value, forma: get('forma').value, momento: mudancas.length ? 'final' : 'inicial', mudancas });
  };
  get('escrever').onsubmit = ev => {
    ev.preventDefault(); limpar();
    if (!get('pergunta').value.trim()) return;
    pendente = API.interpretar(get('pergunta').value);
    get('entendi').textContent = pendente ? 'Entendi assim: ' + API.descrever(pendente) : 'Não entendi. Monte a pergunta com as escolhas acima.';
    get('sim').hidden = get('nao').hidden = !pendente;
    get('confirmar').hidden = false;
  };
  get('sim').onclick = () => { const p = pendente; limpar(); if (p) responder(p); };
  get('nao').onclick = () => { limpar(); get('forma').focus(); };
})();
