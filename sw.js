// Atlas oggi, il collegamento corto. La pagina qui accanto rimanda soltanto a docs/, dove sta il resoconto col suo
// sw.js. Questo file la tiene da parte, così senza rete il rimando parte lo stesso. Non tocca nient'altro.
const DA_PARTE = 'atlas-radice-1';
const QUI = new URL('./', location.href).pathname;
self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(DA_PARTE).then(c => c.add(new Request('./', {cache: 'no-cache'}))).catch(() => {}));
});
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const dove = new URL(e.request.url).pathname;
  if (e.request.mode !== 'navigate' || (dove !== QUI && dove !== QUI + 'index.html')) return;
  e.respondWith(fetch(e.request).then(async r => {
    if (r.ok) await (await caches.open(DA_PARTE)).put('./', r.clone());
    return r;
  }).catch(async () => (await (await caches.open(DA_PARTE)).match('./')) || Response.error()));
});
