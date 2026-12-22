// Universidade Pessoal — service worker
// O app abre e funciona sem internet. Regras:
// 1. Cada versão publicada tem o seu cache, gravado de uma vez só (ou entra tudo, ou nada). Ele nunca recebe arquivo avulso
//    depois: sem internet, a página e os scripts são sempre da mesma versão.
// 2. A página inicial vem da rede, para pegar a versão nova. Sem resposta boa em ESPERA_MS (sem internet, sinal fraco ou
//    servidor com erro), abre a cópia guardada.
// 3. Os outros arquivos da lista vêm da cópia: abre mais rápido e não gasta dados. O endereço leva a versão (?v=...), então
//    um arquivo novo nunca é confundido com o antigo; se não estiver guardado, vem da rede.
// Molde: fonte/sw-molde.js. O sw.js publicado é gerado por fonte/build_app.py, que preenche CACHE e ASSETS.
const CACHE = '';
const ASSETS = [];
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
