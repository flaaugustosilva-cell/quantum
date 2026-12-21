(() => {
  'use strict';
  const aula = globalThis.AULA_EXEMPLO, API = globalThis.UPConsultaAula, get = id => document.getElementById(id), caixas = [];
  const novo = (tag, texto) => Object.assign(document.createElement(tag), { textContent: texto || '' });
  const NOMES = { v: 'A velocidade', f: 'A frequência', l: 'O comprimento de onda' };
  const UNIDADES = { v: ['m/s', 'km/h', 'km/s'], f: ['Hz', 'kHz', 'MHz'], l: ['m', 'cm', 'mm'] };
  const OPCOES = [['', 'segue o que a aula diz'], ['1', 'não muda'], ['2', 'dobra'], ['3', 'triplica'], ['4', 'quadruplica'],
    ['1/2', 'cai pela metade'], ['1/3', 'cai para um terço'], ['1/4', 'cai para um quarto'], ['passa', 'passa a ser…']];
  const EXEMPLOS = ['Qual é o comprimento de onda?', 'Se a frequência dobra, como muda o comprimento de onda?', 'O que é frequência?', 'A frequência passa para 10 Hz. Quanto vale o comprimento de onda?'];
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
  document.body.addEventListener('input', () => { limpar(); ajustar(); });
  ajustar();
  const retiradas = () => caixas.filter(c => !c.checked).map(c => c.value);
  function mostrar(eco, texto, extra, linhasConta, base) {
    get('eco').textContent = eco; get('texto').textContent = texto; get('extra').textContent = extra; get('base').textContent = base;
    get('conta').replaceChildren(...linhasConta.map(l => novo('li', l))); get('conta').hidden = !linhasConta.length;
    get('resposta').hidden = false;
  }
  function responder(pedido) {
    const fora = retiradas(), mudou = pedido.momento === 'final';
    const fator = mudou ? API.calcular(aula, { ...pedido, forma: 'fator' }, fora) : null;
    let r = API.calcular(aula, pedido, fora), usado = pedido;
    if (r.tipo === 'pedir' && fator && fator.tipo === 'fator') { r = fator; usado = { ...pedido, forma: 'fator' }; }   // sem valores, ainda dá para dizer quanto muda
    const nomeDe = p => { const m = /^pergunta:(\d+)$/.exec(p.id); return m ? 'você disse que ' + API.dizer(pedido.mudancas[Number(m[1])]) : 'a aula diz: ' + p.fonte.replace(/^aula: /, ''); };
    if (r.tipo === 'conflito') {
      get('dados').open = true;
      return mostrar(API.descrever(pedido), 'Duas informações não combinam.', 'Desmarque em "Dados da aula" a que não vale, ou mude a pergunta.', r.premissas.map(nomeDe), '');
    }
    const daAula = r.premissas.filter(p => p.fonte !== 'pergunta').map(p => p.fonte.replace(/^aula: /, ''));
    const c = API.conta(aula, usado, fora);
    const extra = r.tipo === 'valor' && fator && fator.tipo === 'fator' ? 'Em relação ao começo: ' + API.mudanca(fator.fator) + '.' : '';
    mostrar(API.descrever(pedido), r.texto, extra, c ? API.mostrarConta(c, pedido.alvo) : [], daAula.length ? 'Da aula: ' + daAula.join('; ') + '.' : '');
  }
  function perguntar(texto, direto) {
    const trecho = API.explicar(aula, texto);
    if (trecho) return mostrar('A aula diz:', trecho.texto, '', [], '');
    pendente = API.interpretar(texto);
    if (pendente && direto) { const p = pendente; pendente = null; return responder(p); }
    get('entendi').textContent = pendente ? 'Entendi assim: ' + API.descrever(pendente) + ' É isso?'
      : 'Não entendi. Sei explicar as palavras da aula e fazer contas com velocidade, frequência e comprimento de onda.';
    get('sim').hidden = get('nao').hidden = !pendente;
    get('confirmar').hidden = false;
  }
  // A leitura destes exemplos é conferida por exemplos.cjs; por isso respondem direto.
  for (const e of EXEMPLOS) {
    const b = novo('button', e); b.type = 'button'; b.className = 'leve';
    b.onclick = () => { limpar(); get('pergunta').value = e; perguntar(e, true); };
    get('exemplos').append(b);
  }
  get('montar').onsubmit = ev => {
    ev.preventDefault(); limpar();
    const mudancas = [];
    for (const g of 'vfl') {
      const { linha, como, numero, unidade } = linhas[g];
      if (linha.hidden || !como.value) continue;
      mudancas.push(como.value === 'passa' ? { grandeza: g, momento: 'final', valor: numero.value.trim().replace(',', '.'), unidade: unidade.value } : { grandeza: g, fator: como.value });
    }
    responder({ alvo: get('alvo').value, forma: 'valor', momento: mudancas.length ? 'final' : 'inicial', mudancas });
  };
  get('escrever').onsubmit = ev => {
    ev.preventDefault(); limpar();
    if (!get('pergunta').value.trim()) return;
    perguntar(get('pergunta').value, false);
  };
  get('sim').onclick = () => { const p = pendente; limpar(); if (p) responder(p); };
  get('nao').onclick = () => { limpar(); get('escolhas').open = true; get('alvo').focus(); };
})();
