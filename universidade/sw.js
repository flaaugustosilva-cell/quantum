// Universidade Pessoal — service worker
// Regra (22/12/2026): a página e os arquivos dela são SEMPRE da mesma versão.
// 1. Cada versão tem um cache próprio, instalado inteiro ou não instalado. Cada arquivo é conferido pelo conteúdo (SHA-256):
//    logo depois de uma publicação, o servidor pode devolver um arquivo antigo; nesse caso nada muda e a próxima abertura tenta de novo.
// 2. A página e os arquivos da lista vêm só desse cache, com ou sem internet. Antes a página vinha da rede e podia chegar
//    antiga com um script novo.
// 3. A versão nova é procurada ao abrir o app. Pronta, a página se recarrega sozinha se ainda não foi tocada (fonte/build_app.py).
// Molde: fonte/sw-molde.js. O sw.js publicado é gerado por fonte/build_app.py, que preenche CACHE e ASSETS.
const CACHE = 'universidade-83701967ff';
const ASSETS = {"./index.html": "a07655038d69161b", "./manifest.webmanifest": "9025b3f5f931e4e7", "./icon-192.png": "aa38f38b914aefd5", "./icon-512.png": "414d169646de6bb3", "./vendor/tracos.json": "33de57c20f67afeb", "./caderno/index.html": "56cdb7375170b3dd", "./caderno/mapa-m01-u01.svg": "b7958611f02a089c", "./caderno/mapa-m01-u02.svg": "fe14e9e6d89293d9", "./caderno/mapa-m01-u03.svg": "1cf760baf76f6577", "./app/nucleo.js": "3449f0b3db60cd07", "./app/migracoes.js": "07a3bd7c6860e215", "./conteudo/ids-legado.js": "afddb28fa669d740", "./app/backup.js": "fc4876e7d2273bc0", "./conteudo/curriculo.js": "f984b2b1002e9a26", "./conteudo/documentos.js": "c89356377a19964e", "./conteudo/situacao.js": "3ba0d2c8ded80aa9", "./conteudo/complementos.js": "af85bd915dd191a7", "./conteudo/caderno.js": "d2f81e4c8bcde87d", "./conteudo/unidades/_registro.js": "f961a74400c41b26", "./conteudo/unidades/M01.U01.js": "4af8719c22520955", "./conteudo/unidades/M01.U02.js": "1fd2b5be693054e7", "./conteudo/unidades/M01.U03.js": "4331693a90b4292d", "./conteudo/materiais-decisoes.js": "3d7c84ece4284566", "./conteudo/percursos/M01.U01.js": "eed477f754c16ac8", "./conteudo/percursos/M01.U02.js": "c73086b93a4f1773", "./conteudo/percursos/M01.U03.js": "258f798468576290", "./conteudo/percursos/M01.U04.js": "0640a9c20b2a6505", "./conteudo/percursos/M01.U05.js": "49797da96d470659", "./conteudo/percursos/M01.U06.js": "0c3e624fb99d062d", "./conteudo/percursos/M01.U07.js": "047685936e32a247", "./conteudo/percursos/M01.U08.js": "8348f3222efe219b", "./conteudo/diagnosticos/M01.js": "94704e7b53108b62", "./vendor/hanzi-writer.min.js": "17b11a1e025b780c", "./conteudo/pronuncia.js": "5e97e5a5098d8184", "./conteudo/recomendacoes.js": "ee8f685d26dd6b81", "./conteudo/como-aprender.js": "e3473fd1ced8daa1", "./app/pronuncia.js": "dc80e31739c92e65", "./app/escrita.js": "589f89a2c0ff6418", "./app/trilha.js": "5c3524c5111574cb", "./app/revisar.js": "0d5c0aa3b9446c61", "./app/recomendacoes.js": "a53d75138eb54f21", "./app/libras.js": "4a4a7cd4b3a2dcf3", "./app/materiais.js": "f2e2933022fb4694", "./app/figuras.js": "33a4893a39ca5866", "./app/percurso.js": "705c1ff988d6befd", "./app/diagnostico.js": "1348a3170a1b8d4a", "./app/conta.js": "8e9b04923cc1314c", "./app/universidade.js": "0e556e8c659a4770", "./app/acesso.js": "5af1c94e89eac589", "./app/consulta-aulas.js": "a1a7e0095cf3b051", "./app/consulta.js": "84747611a8723478"};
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
