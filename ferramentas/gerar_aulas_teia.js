// Copia os trechos das aulas para teia_aulas.py, na raiz do repositório: é o que a TEIA lê quando o Flavio pergunta no QUANTUM.
// Usa a mesma lista do "Pergunte às aulas" do App (app/consulta-aulas.js): o percurso piloto, ainda em teste, fica fora.
// Uso: node ferramentas/gerar_aulas_teia.js            grava teia_aulas.py
//      node ferramentas/gerar_aulas_teia.js conferir   só confere se está em dia
'use strict';
const crypto = require('crypto'), fs = require('fs'), path = require('path'), vm = require('vm');
const RAIZ = path.join(__dirname, '../universidade'), SAIDA = path.join(__dirname, '..', 'teia_aulas.py');
const TIPOS = ['ideia', 'ponto', 'glossario', 'pergunta', 'sintese', 'autor', 'resumo'];

function gerar() {
  const janela = { UP: { unidades: [], registrarUnidade(u) { this.unidades.push(u); } } };
  janela.window = janela;
  const contexto = vm.createContext(janela);
  const unidades = fs.readdirSync(path.join(RAIZ, 'conteudo/unidades')).filter(n => /^M\d\d\.U\d\d\.js$/.test(n)).sort();
  const hash = crypto.createHash('sha256');
  for (const n of [...unidades.map(u => `unidades/${u}`), 'caderno.js', 'complementos.js', 'curriculo.js']) {
    const texto = fs.readFileSync(path.join(RAIZ, 'conteudo', n), 'utf8').replace(/\r\n/g, '\n');
    hash.update(texto);
    vm.runInContext(texto, contexto);
  }
  const base = require('../universidade/app/consulta-aulas.js').montar({
    unidades: janela.UP.unidades, caderno: janela.UP_CADERNO, complementos: janela.UP_COMPLEMENTOS, curriculo: janela.UP_CURRICULO,
  });
  const vistos = new Set(), linhas = [];
  for (const b of base.filter(x => TIPOS.includes(x.tipo))) {
    const titulo = b.tipo === 'pergunta' ? b.q : b.t, texto = String(b.x).replace(/\s+/g, ' ').trim(), chave = `${titulo}|${texto}`;
    if (!texto || vistos.has(chave)) continue;
    vistos.add(chave);
    linhas.push(`    (${[b.u || '', b.tipo, titulo || '', texto].map(t => JSON.stringify(t)).join(', ')}),`);
  }
  return `"""Trechos das aulas da Universidade que a TEIA lê no QUANTUM: (unidade, tipo, título, texto).

Gerado por ferramentas/gerar_aulas_teia.js: não editar à mão. Mudou uma aula? Rode o gerador de novo.
"""

# SHA-256 dos arquivos das aulas, juntos: um teste avisa quando este módulo ficou atrasado.
ORIGEM = "${hash.digest('hex')}"

TRECHOS = (
${linhas.join('\n')}
)
`;
}

module.exports = { gerar, SAIDA };
if (require.main === module) {
  const novo = gerar();
  if (process.argv[2] === 'conferir') {
    const emDia = fs.existsSync(SAIDA) && fs.readFileSync(SAIDA, 'utf8').replace(/\r\n/g, '\n') === novo;
    console.log(emDia ? 'teia_aulas.py está em dia.' : 'teia_aulas.py está atrasado: rode o gerador.');
    process.exitCode = emDia ? 0 : 1;
  } else {
    fs.writeFileSync(SAIDA, novo);
    console.log('teia_aulas.py gravado.');
  }
}
