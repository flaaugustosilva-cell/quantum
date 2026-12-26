// Uso: node extrair.js PASTA_DOS_PERCURSOS > unidades.json
const fs = require('fs'), vm = require('vm'), path = require('path');
const window = {};
for (let n = 1; n <= 8; n++) {
  vm.runInNewContext(fs.readFileSync(path.join(process.argv[2], `M01.U0${n}.js`), 'utf8'), { window });
}
process.stdout.write(JSON.stringify(window.UP_PERCURSOS));
