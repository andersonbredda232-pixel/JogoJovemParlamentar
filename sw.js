/* ======================================================================
   SERVICE WORKER — faz o jogo abrir sem internet (ADR-002)
   ----------------------------------------------------------------------
   IMPORTANTE: a cada publicação, aumente o número da versão abaixo
   (v31 → v32...). Sem isso, quem já abriu o jogo continua com a versão
   antiga guardada no aparelho.
   ====================================================================== */
const CACHE = 'jovem-parlamentar-v33';

// Arquivos guardados na instalação. Arquivo novo que precise funcionar
// sem internet entra nesta lista.
const FILES = [
  './',
  './index.html',
  './perguntas.json',
  './manifest.webmanifest',
  './icon-192.png',
  './icon-512.png',
  './icon-maskable-192.png',
  './icon-maskable-512.png',
  './apple-touch-icon.png',
  './favicon-32.png',
  './fontes/bebas-neue.woff2',
  './fontes/montserrat.woff2',
];

// Instalação: guarda todos os arquivos de uma vez.
self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(FILES)).then(() => self.skipWaiting()));
});

// Ativação: apaga as versões antigas.
self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(key => key !== CACHE).map(key => caches.delete(key))))
      .then(() => self.clients.claim()),
  );
});

// Pedidos: abre na hora com a cópia guardada e, ao mesmo tempo, busca a
// versão nova na internet para a próxima abertura ("stale-while-revalidate").
// Sem internet e sem cópia, devolve o index.html guardado.
// Duas exceções (ADR-019):
//  - perguntas.json: busca primeiro na internet, para as perguntas editadas
//    na administração chegarem logo; sem internet, usa a cópia guardada;
//  - admin.html: nunca passa pelo cache; a administração trabalha sempre
//    com os arquivos reais.
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET' || url.origin !== self.location.origin) return;
  if (url.pathname.endsWith('/admin.html')) return;
  if (url.pathname.endsWith('/perguntas.json')) {
    event.respondWith(
      caches.open(CACHE).then(cache =>
        fetch(event.request)
          .then(response => {
            if (response.ok) cache.put('./perguntas.json', response.clone());
            return response;
          })
          .catch(() => cache.match('./perguntas.json')),
      ),
    );
    return;
  }
  event.respondWith(
    caches.open(CACHE).then(cache =>
      cache.match(event.request, { ignoreSearch: true }).then(cached => {
        const rede = fetch(event.request)
          .then(response => {
            if (response.ok) cache.put(event.request, response.clone());
            return response;
          })
          .catch(() => cached || cache.match('./index.html'));
        if (cached) {
          event.waitUntil(rede.catch(() => {}));
          return cached;
        }
        return rede;
      }),
    ),
  );
});
