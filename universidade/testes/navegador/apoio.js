// Apoio aos testes no navegador: servidor estático da pasta do repositório e dados fictícios.
'use strict';
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const RAIZ = path.join(__dirname, '..', '..');
const TIPOS = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };

function servidor(raiz = RAIZ) {
  return new Promise(ok => {
    const s = http.createServer((req, res) => {
      let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
      if (p.endsWith('/')) p += 'index.html';
      const arq = path.join(raiz, p);
      if (!arq.startsWith(raiz) || !fs.existsSync(arq) || fs.statSync(arq).isDirectory()) { res.writeHead(404); res.end(); return; }
      res.writeHead(200, { 'content-type': TIPOS[path.extname(arq)] || 'application/octet-stream' });
      fs.createReadStream(arq).pipe(res);
    });
    s.listen(0, '127.0.0.1', () => ok({ url: `http://127.0.0.1:${s.address().port}/`, fechar: () => new Promise(r => s.close(r)) }));
  });
}

// Registros fictícios, um por área. Nenhum dado pessoal.
const FICTICIOS = {
  up_universidade_v1: { esquema: 2, mode: 'estudos', tab: 'caderno', srs: { 'q:M01.U01:b1:p01': { ivl: 3, due: 4102444800000, reps: 2 } },
    un: { 'M01.U01': { aval: {}, conclusao: { data: '2000-01-02' }, revisoes: [{ data: '2000-01-03', resultado: 'retida', nota: 'FICTICIO-REV', etapa: 0 }], passo: 1, proxima: '2000-01-10' } },
    mapas: { 'M01.U01:b1': [{ a: 'A', r: 'FICTICIO-LIG', b: 'B' }] }, contrib: { 'M01.U01': [{ data: '2000-01-01', agente: 'Estudante', contribuicao: 'FICTICIO-CONTRIB', estado: 'Pendente', destino: 'Caderno' }] },
    mat: {}, meusMateriais: [{ id: 'meu-1', titulo: 'FICTICIO-MAT', autor: '', url: '', tipo: 'Livro', idioma: '' }], pratica: { 'M01.U01:b1': { best: 50, last: 50, date: '2000-01-01' } } },
  up_idiomas_v2: { version: 2, xp: 4321, srs: {}, targetLang: 'en', streak: 3, lastDay: '2000-01-01', customWords: [] },
  up_trilha_v1: { meta: 30, dia: { data: '2000-01-01', xp: 7 }, en: { feitas: { 'FICTICIO-LICAO': 1 }, erros: {} }, zh: { feitas: {}, erros: {} } },
  up_libras_v1: { ativo: false, sinais: { 'FICTICIO-SINAL': { descricao: 'FICTICIO-DESCRICAO' } } },
  up_recomendacoes_v1: { filtro: 'todos', marcas: { 'FICTICIO-REC': 'quero' } }
};

// Marca, em cada registro, um valor que precisa sobreviver à abertura e ao uso do app.
const MARCAS = {
  up_universidade_v1: o => o.contrib['M01.U01'][0].contribuicao === 'FICTICIO-CONTRIB' && o.un['M01.U01'].revisoes[0].nota === 'FICTICIO-REV' && o.mapas['M01.U01:b1'][0].r === 'FICTICIO-LIG' && o.srs['q:M01.U01:b1:p01'].reps === 2,
  up_idiomas_v2: o => o.xp === 4321 && o.streak >= 0,
  up_trilha_v1: o => o.meta === 30 && o.en.feitas['FICTICIO-LICAO'] === 1,
  up_libras_v1: o => o.sinais['FICTICIO-SINAL'].descricao === 'FICTICIO-DESCRICAO',
  up_recomendacoes_v1: o => o.marcas['FICTICIO-REC'] === 'quero'
};

// Item do menu do QUANTUM: na tela inicial o botão fica no cabeçalho do app; no estudo, no cabeçalho do Q.
async function menu(p, item) {
  const topo = p.locator('#abrir-menu');
  await (await topo.isVisible() ? topo : p.locator('#up-q #menuQ')).click();
  await p.locator('#up-q ' + item).click();
}

// A janela do QUANTUM sobre o estudo. O toque real no botão da aula está em so-trilha.test.js.
const abrirQ = p => p.evaluate(() => window.UPQ.abrir());

// O conteúdo do piloto v2 continua como material de teste: exercita todos os tipos de etapa. O v3.2, em linguagem simples, tem
// teste próprio (m01u01-v32.test.js).
const V2 = fs.readFileSync(path.join(__dirname, '..', 'versoes', 'M01.U01.v2.js'), 'utf8');
const ehPercurso = url => url.includes('conteudo/percursos/M01.U01.js');
const servirV2 = r => r.fulfill({ contentType: 'text/javascript; charset=utf-8', body: V2 });
// Registro fictício com o diagnóstico do módulo já concluído (ele vem antes da primeira etapa).
const DIAG_FEITO = { 'M01.U00@v3': { passos: { diagnostico: { feito: '2000-01-01' } }, respostas: {}, escolhas: {}, ajudas: [] } };
const comDiag = ini => { const c = JSON.parse(JSON.stringify(ini)); c.up_universidade_v1 = Object.assign({ esquema: 2 }, c.up_universidade_v1); c.up_universidade_v1.percursoPiloto = Object.assign({}, DIAG_FEITO, c.up_universidade_v1.percursoPiloto); return c; };
// "Mais" (22/12/2026): plano do dia, acompanhamento, módulos e cópia ficam recolhidos no fim da trilha.
const abrirMais = p => p.evaluate(() => { const d = document.querySelector('.up-mais'); if (d) d.open = true; });
// Marca etapas como feitas (dado fictício) para testar uma etapa adiante: as seguintes ficam bloqueadas até lá.
const ETAPAS = ['u01-comeco', 'u01-diagnostico', 'u01-aula', 'u01-relato-causa', 'u01-fontes', 'u01-laboratorio', 'u01-sintese', 'u01-avaliacao'];
const liberarAte = (p, id, oficial = false) => p.evaluate(([ids, of]) => {
  const { S, irPara } = window.__universidade, g = of ? 'percurso' : 'percursoPiloto', p = window.UP_PERCURSOS.find(x => x.codigo === 'M01.U01'), k = of ? 'M01.U01' : 'M01.U01@v' + p.versao;
  S[g] = S[g] || {}; const r = S[g][k] = S[g][k] || {}; r.passos = r.passos || {};
  ids.filter(i => p.passos.some(s => s.id === i)).forEach(i => { r.passos[i] = r.passos[i] || { feito: '2000-01-02' }; });
  irPara('percurso');
}, [ETAPAS.slice(0, ETAPAS.indexOf(id)), oficial]);

module.exports = { V2, servidor, menu, abrirMais, liberarAte, ehPercurso, servirV2, comDiag, abrirQ, FICTICIOS, MARCAS, RAIZ };
