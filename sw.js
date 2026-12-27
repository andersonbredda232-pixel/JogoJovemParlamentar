/* ======================================================================
   SERVICE WORKER — faz o jogo abrir sem internet (ADR-002)
   ----------------------------------------------------------------------
   IMPORTANTE: a cada publicação, aumente o número da versão abaixo
   (v31 → v32...). Sem isso, quem já abriu o jogo continua com a versão
   antiga guardada no aparelho.
   ====================================================================== */
const CACHE = 'jovem-parlamentar-v34';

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

// Instalação: guarda todos os arquivos de uma vez. cache: 'reload' busca
// direto no servidor, para não guardar uma cópia antiga que esteja no cache
// do navegador (ADR-021).
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE)
      .then(cache => cache.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))))
      .then(() => self.skipWaiting()),
  );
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
//    na administração chegarem logo; sem internet, ou se a internet demorar
//    mais de 3 segundos, usa a cópia guardada (ADR-021);
//  - admin.html: nunca passa pelo cache; a administração trabalha sempre
//    com os arquivos reais.
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET' || url.origin !== self.location.origin) return;
  if (url.pathname.endsWith('/admin.html')) return;
  if (url.pathname.endsWith('/perguntas.json')) {
    event.respondWith(
      caches.open(CACHE).then(cache => {
        const rede = fetch(event.request).then(response => {
          if (response.ok) cache.put('./perguntas.json', response.clone());
          return response;
        });
        const prazo = new Promise(ok => setTimeout(ok, 3000)).then(() => cache.match('./perguntas.json'));
        // o que chegar primeiro: a rede, ou a cópia guardada depois de 3 s
        // (sem cópia guardada, continua esperando a rede)
        return Promise.race([rede, prazo.then(c => c || rede)]).catch(() => cache.match('./perguntas.json'));
      }),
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
