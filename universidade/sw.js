// Universidade Pessoal — service worker
// Estratégia "rede primeiro": com internet, sempre pega a versão mais nova; sem internet, usa a cópia guardada.
const CACHE = 'universidade-8ff904da08';
const ASSETS = ["./app/consulta.js", "./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./app/nucleo.js", "./app/migracoes.js", "./conteudo/ids-legado.js", "./app/backup.js", "./conteudo/curriculo.js", "./conteudo/documentos.js", "./conteudo/situacao.js", "./conteudo/complementos.js", "./conteudo/caderno.js", "./conteudo/unidades/_registro.js", "./conteudo/pronuncia.js", "./conteudo/recomendacoes.js", "./app/pronuncia.js", "./app/trilha.js", "./app/escrita.js", "./vendor/hanzi-writer.min.js", "./vendor/tracos.json", "./app/revisar.js", "./app/recomendacoes.js", "./app/libras.js", "./app/universidade.js", "./conteudo/materiais-decisoes.js", "./app/materiais.js", "./app/percurso.js", "./conteudo/unidades/M01.U01.js", "./conteudo/unidades/M01.U02.js", "./conteudo/unidades/M01.U03.js", "./conteudo/percursos/M01.U01.js"];

// P3: a versão nova só é ativada depois de guardar TODOS os arquivos dela (addAll falha inteiro se faltar um);
// até lá o service worker anterior e o cache dele continuam servindo o app sem internet.
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)));
  self.skipWaiting();
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  e.respondWith(
    fetch(e.request, { cache: 'no-store' })
      .then(res => {
        if (res && res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }
        return res;
      })
      .catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match('./index.html')))
  );
});
