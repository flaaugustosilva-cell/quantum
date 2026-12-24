// Universidade Pessoal — service worker
// Regra (22/12/2026): a página e os arquivos dela são SEMPRE da mesma versão.
// 1. Cada versão tem um cache próprio, instalado inteiro ou não instalado. Cada arquivo é conferido pelo conteúdo (SHA-256):
//    logo depois de uma publicação, o servidor pode devolver um arquivo antigo; nesse caso nada muda e a próxima abertura tenta de novo.
// 2. A página e os arquivos da lista vêm só desse cache, com ou sem internet. Antes a página vinha da rede e podia chegar
//    antiga com um script novo.
// 3. A versão nova é procurada ao abrir o app. Pronta, a página se recarrega sozinha se ainda não foi tocada (fonte/build_app.py).
// Molde: fonte/sw-molde.js. O sw.js publicado é gerado por fonte/build_app.py, que preenche CACHE e ASSETS.
const CACHE = '';
const ASSETS = {};
const PREFIXOS = ['universidade-', 'trilingua-']; // só os caches deste app

async function baixar(caminho) {
  // O endereço com a versão evita a cópia antiga guardada no servidor ou no navegador.
  const res = await fetch(`${caminho}?v=${ASSETS[caminho]}`, { cache: 'reload' });
  if (!res.ok) throw new Error('não chegou: ' + caminho);
  const soma = new Uint8Array(await crypto.subtle.digest('SHA-256', await res.clone().arrayBuffer()));
  if (![...soma].map(b => b.toString(16).padStart(2, '0')).join('').startsWith(ASSETS[caminho])) throw new Error('outra versão: ' + caminho);
  return [caminho, res];
}

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const prontos = await Promise.all(Object.keys(ASSETS).map(baixar));
    const c = await caches.open(CACHE);
    await Promise.all(prontos.map(([caminho, res]) => c.put(caminho, res)));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE && PREFIXOS.some(p => k.startsWith(p))).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  const raiz = new URL('./', location.href).pathname;
  // Endereço de pasta (o app e o caderno) quer dizer o index.html dela.
  const caminho = url.pathname.startsWith(raiz) ? './' + url.pathname.slice(raiz.length).replace(/(^|\/)$/, '$1index.html') : '';
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    const guardado = Object.hasOwn(ASSETS, caminho) && await c.match(caminho);
    if (guardado) return guardado;
    // Fora da lista (por exemplo, o Caderno): rede primeiro; sem internet, a última cópia.
    try {
      const res = await fetch(e.request, { cache: 'no-store' });
      if (res.ok && !Object.hasOwn(ASSETS, caminho)) c.put(e.request, res.clone()).catch(() => {});
      return res;
    } catch (erro) {
      const copia = await c.match(e.request, { ignoreSearch: true }) || (e.request.mode === 'navigate' && await c.match('./index.html'));
      if (copia) return copia;
      throw erro;
    }
  })());
});
