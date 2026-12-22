// Universidade Pessoal — service worker
// O app abre e funciona sem internet. Regras:
// 1. Cada versão publicada tem o seu cache, gravado de uma vez só (ou entra tudo, ou nada). Ele nunca recebe arquivo avulso
//    depois: sem internet, a página e os scripts são sempre da mesma versão.
// 2. A página inicial vem da rede, para pegar a versão nova. Sem resposta boa em ESPERA_MS (sem internet, sinal fraco ou
//    servidor com erro), abre a cópia guardada.
// 3. Os outros arquivos da lista vêm da cópia: abre mais rápido e não gasta dados. O endereço leva a versão (?v=...), então
//    um arquivo novo nunca é confundido com o antigo; se não estiver guardado, vem da rede.
// Molde: fonte/sw-molde.js. O sw.js publicado é gerado por fonte/build_app.py, que preenche CACHE e ASSETS.
const CACHE = 'universidade-806d64e2ff';
const ASSETS = ["./", "./index.html", "./caderno/", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./vendor/tracos.json", "./caderno/index.html", "./caderno/mapa-m01-u01.svg", "./caderno/mapa-m01-u02.svg", "./caderno/mapa-m01-u03.svg", "./app/nucleo.js?v=3449f0b3db", "./app/migracoes.js?v=07a3bd7c68", "./conteudo/ids-legado.js?v=afddb28fa6", "./app/backup.js?v=fc4876e7d2", "./conteudo/curriculo.js?v=f984b2b100", "./conteudo/documentos.js?v=c89356377a", "./conteudo/situacao.js?v=3ba0d2c8de", "./conteudo/complementos.js?v=cacab6488e", "./conteudo/caderno.js?v=d2f81e4c8b", "./conteudo/unidades/_registro.js?v=f961a74400", "./conteudo/unidades/M01.U01.js?v=4af8719c22", "./conteudo/unidades/M01.U02.js?v=1fd2b5be69", "./conteudo/unidades/M01.U03.js?v=4331693a90", "./conteudo/materiais-decisoes.js?v=1de3928682", "./conteudo/percursos/M01.U01.js?v=f4748b8d67", "./vendor/hanzi-writer.min.js?v=17b11a1e02", "./conteudo/pronuncia.js?v=5e97e5a509", "./conteudo/recomendacoes.js?v=ee8f685d26", "./app/pronuncia.js?v=dc80e31739", "./app/escrita.js?v=589f89a2c0", "./app/trilha.js?v=625f5db054", "./app/revisar.js?v=f4942ea9e6", "./app/recomendacoes.js?v=d84c0e9674", "./app/libras.js?v=62d37b04cd", "./app/materiais.js?v=f2e2933022", "./app/percurso.js?v=d664c5b0bc", "./app/conta.js?v=9367965a35", "./app/universidade.js?v=fa0f26b840", "./app/acesso.js?v=5af1c94e89", "./app/consulta-aulas.js?v=a1a7e0095c", "./app/consulta.js?v=99689cbf41"];
const PREFIXOS = ['universidade-', 'trilingua-']; // só os caches deste app: outros sites do mesmo endereço ficam intactos
const ESPERA_MS = 4000;

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE)
      .then(c => c.addAll(ASSETS.map(u => new Request(u, { cache: 'reload' }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE && PREFIXOS.some(p => k.startsWith(p))).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

const guardado = (pedido, opcoes) => caches.open(CACHE).then(c => c.match(pedido, opcoes));

async function pagina(pedido) {
  const copia = await guardado('./index.html');
  if (!copia) return fetch(pedido, { cache: 'no-store' });
  let relogio;
  const espera = new Promise(ok => { relogio = setTimeout(ok, ESPERA_MS); });
  const rede = fetch(pedido, { cache: 'no-store' }).catch(() => null);
  const res = await Promise.race([rede, espera]);
  clearTimeout(relogio);
  return res && res.ok ? res : copia;
}

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  const raiz = new URL('./', location.href).href, endereco = url.origin + url.pathname;
  if (e.request.mode === 'navigate' && (endereco === raiz || endereco === raiz + 'index.html')) {
    e.respondWith(pagina(e.request));
    return;
  }
  e.respondWith(guardado(e.request, { ignoreSearch: e.request.mode === 'navigate' }).then(r => r || fetch(e.request)));
});
