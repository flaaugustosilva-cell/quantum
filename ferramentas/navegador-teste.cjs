'use strict';
// Só para os testes do App (rodada 006). Dois usos, sempre com perfil temporário e sem abrir site nenhum:
//   node navegador-teste.cjs            abre e fecha um navegador; mostra "chromium", "chrome", "msedge" ou "nenhum"
//   NODE_OPTIONS=--require ...          com QUANTUM_NAVEGADOR=chrome|msedge, os testes usam esse navegador do PC
const path = require('node:path');
// A ponte usa a mesma dependência da Universidade. Resolver a partir da pasta
// da ponte deixava o teste ponta a ponta sem o navegador alternativo.
const carregar = () => {
  const pasta = process.cwd();
  const app = path.basename(pasta) === 'ponte' ? path.join(pasta, '..', 'universidade') : pasta;
  return require(path.join(app, 'node_modules', 'playwright')).chromium;
};

if (require.main === module) {
  (async () => {
    let achado = 'nenhum', chromium = null;
    try { chromium = carregar(); } catch (e) {}
    for (const nome of chromium ? ['chromium', 'chrome', 'msedge'] : []) {
      try {
        const n = await chromium.launch({ timeout: 15000, ...(nome === 'chromium' ? {} : { channel: nome }) });
        await n.close(); achado = nome; break;
      } catch (e) {}
    }
    console.log(achado);
    process.exit(achado === 'nenhum' ? 1 : 0);
  })();
} else if (['chrome', 'msedge'].includes(process.env.QUANTUM_NAVEGADOR)) {
  let chromium = null;
  try { chromium = carregar(); } catch (e) {} // npm e outros processos sem o Playwright seguem iguais
  if (chromium) { const abrir = chromium.launch.bind(chromium); chromium.launch = o => abrir({ ...o, channel: process.env.QUANTUM_NAVEGADOR }); }
}
